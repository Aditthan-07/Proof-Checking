import re
import numpy as np
try:
    from sentence_transformers import SentenceTransformer, util
    HAS_ST = True
except ImportError:
    HAS_ST = False


class TextConsistencyChecker:
    """
    Modular Text Statement Consistency Checker.
    Computes semantic similarity and contradiction scores across suspect statements
    using pretrained SentenceTransformer embeddings and NLP feature extraction.
    """
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model_name = model_name
        self.model = None
        if HAS_ST:
            try:
                self.model = SentenceTransformer(self.model_name)
            except Exception as e:
                print(f"[TextConsistencyChecker] SentenceTransformer init fallback: {e}")
                self.model = None

    def _fallback_similarity(self, text1: str, text2: str) -> float:
        """
        Fallback word-level Jaccard + n-gram similarity measure if transformer model is loading/offline.
        """
        w1 = set(re.findall(r'\w+', text1.lower()))
        w2 = set(re.findall(r'\w+', text2.lower()))
        if not w1 or not w2:
            return 0.0
        intersection = len(w1.intersection(w2))
        union = len(w1.union(w2))
        jaccard = intersection / union if union > 0 else 0.0
        
        # Check for direct negation contradictions (e.g. "was present" vs "was not present")
        negations = {'not', 'no', 'never', 'didn\'t', 'wasn\'t', 'haven\'t', 'denied', 'false', 'absent'}
        has_neg1 = bool(w1.intersection(negations))
        has_neg2 = bool(w2.intersection(negations))
        
        if has_neg1 != has_neg2 and jaccard > 0.3:
            # Significant overlap but opposite polarity -> direct contradiction
            return max(0.05, jaccard * 0.25)
            
        return float(np.clip(jaccard, 0.1, 0.95))

    def compute_pair_similarity(self, text1: str, text2: str) -> float:
        """
        Computes cosine similarity between a pair of statements [0.0, 1.0].
        """
        if self.model is not None:
            try:
                emb1 = self.model.encode(text1, convert_to_tensor=True)
                emb2 = self.model.encode(text2, convert_to_tensor=True)
                sim = util.cos_sim(emb1, emb2).item()
                
                # Check direct negation penalty
                w1 = set(re.findall(r'\w+', text1.lower()))
                w2 = set(re.findall(r'\w+', text2.lower()))
                negations = {'not', 'no', 'never', "didn't", "wasn't", 'absent', 'denied', 'fake'}
                if (bool(w1.intersection(negations)) != bool(w2.intersection(negations))) and sim > 0.4:
                    sim = sim * 0.4  # Penalize contradictory negation
                return float(np.clip(sim, 0.0, 1.0))
            except Exception as e:
                print(f"[TextConsistencyChecker] Encoding error, using fallback: {e}")
        
        return self._fallback_similarity(text1, text2)

    def analyze_statements(self, statements: list[str]) -> dict:
        """
        Analyzes a list of 2 or more suspect statements.
        Returns pairwise similarity matrix, contradiction flags, overall inconsistency score, and findings.
        """
        # Clean & sanitize input statements
        cleaned_statements = [s.strip() for s in statements if s and s.strip()]
        
        if len(cleaned_statements) < 2:
            return {
                "error": "At least 2 non-empty suspect statements are required for consistency verification.",
                "inconsistency_score": 0.0,
                "is_inconsistent": False,
                "pairwise_analysis": []
            }

        n = len(cleaned_statements)
        pairwise_results = []
        similarities = []

        for i in range(n):
            for j in range(i + 1, n):
                s1 = cleaned_statements[i]
                s2 = cleaned_statements[j]
                sim = self.compute_pair_similarity(s1, s2)
                similarities.append(sim)

                if sim >= 0.75:
                    status = "Consistent"
                    desc = "High semantic similarity and coherent narrative."
                elif sim >= 0.50:
                    status = "Minor Discrepancy"
                    desc = "Moderate similarity with slight variations in details or phrasing."
                else:
                    status = "Contradictory / Inconsistent"
                    desc = "Low semantic alignment or conflicting statement claims detected."

                pairwise_results.append({
                    "pair": [i + 1, j + 1],
                    "statement_1": s1,
                    "statement_2": s2,
                    "similarity_score": round(sim, 4),
                    "status": status,
                    "description": desc
                })

        # Overall text inconsistency score = 1.0 - min_similarity (or weighted average of low similarities)
        min_sim = min(similarities)
        avg_sim = float(np.mean(similarities))
        
        # High inconsistency if minimum similarity between any pair is low
        inconsistency_score = float(np.clip(1.0 - min_sim, 0.0, 1.0))
        is_inconsistent = inconsistency_score > 0.40

        if inconsistency_score > 0.60:
            verdict = "Significant statement contradictions detected."
            details = (
                f"Minimum pairwise statement similarity is {min_sim*100:.1f}%. "
                f"Suspect accounts contain conflicting factual claims or timeline discrepancies."
            )
        elif inconsistency_score > 0.40:
            verdict = "Moderate statement inconsistency observed."
            details = (
                f"Average pairwise similarity is {avg_sim*100:.1f}%. "
                f"Statements show notable variations in details."
            )
        else:
            verdict = "Statements demonstrate high mutual consistency."
            details = (
                f"Pairwise similarity averages {avg_sim*100:.1f}%, indicating harmonious suspect testimony."
            )

        return {
            "inconsistency_score": round(inconsistency_score, 4),
            "average_similarity": round(avg_sim, 4),
            "min_similarity": round(min_sim, 4),
            "is_inconsistent": is_inconsistent,
            "verdict": verdict,
            "details": details,
            "pairwise_analysis": pairwise_results
        }


# Global checker instance
checker = TextConsistencyChecker()
