import io
import hashlib
from typing import Dict, Any, Optional
from PIL import Image, ExifTags


class MetadataForensicsExtractor:
    """
    Forensic EXIF and cryptographic metadata analyzer.
    Extracts camera hardware profile, timestamp records, software editing traces,
    and computes cryptographic hashes for legal chain of custody.
    """
    KNOWN_EDITING_SOFTWARE = [
        "photoshop", "gimp", "lightroom", "canva", "snapseed", 
        "affinity", "pixelmator", "paint.net", "picsart", "vsco"
    ]

    @staticmethod
    def compute_hashes(image_bytes: bytes) -> Dict[str, str]:
        """
        Computes SHA-256 and MD5 hashes of evidence payload.
        """
        sha256 = hashlib.sha256(image_bytes).hexdigest()
        md5 = hashlib.md5(image_bytes).hexdigest()
        return {
            "sha256": sha256,
            "md5": md5,
            "byte_size": len(image_bytes)
        }

    def analyze_metadata(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Analyzes EXIF headers and metadata signatures from image bytes.
        """
        hashes = self.compute_hashes(image_bytes)
        try:
            pil_img = Image.open(io.BytesIO(image_bytes))
            raw_exif = pil_img.getexif()
        except Exception as e:
            return {
                "hashes": hashes,
                "has_exif": False,
                "error": f"Failed to extract metadata: {str(e)}",
                "risk_indicator": "CORRUPTED_OR_UNKNOWN"
            }

        if not raw_exif:
            return {
                "hashes": hashes,
                "has_exif": False,
                "software_signature": None,
                "software_editing_detected": False,
                "camera_make": None,
                "camera_model": None,
                "datetime_original": None,
                "risk_indicator": "METADATA_STRIPPED",
                "notes": "No EXIF headers detected. Image metadata may have been deliberately stripped or re-encoded."
            }

        exif_dict = {}
        for tag_id, value in raw_exif.items():
            tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
            # Convert non-serializable objects to string
            if isinstance(value, (bytes, bytearray)):
                try:
                    value = value.decode('utf-8', errors='ignore').strip('\x00')
                except Exception:
                    value = str(value)
            exif_dict[tag_name] = value

        software = str(exif_dict.get("Software", "")).strip()
        software_detected = False
        detected_software_name = None

        if software:
            sw_lower = software.lower()
            for sw_kw in self.KNOWN_EDITING_SOFTWARE:
                if sw_kw in sw_lower:
                    software_detected = True
                    detected_software_name = software
                    break

        camera_make = exif_dict.get("Make")
        camera_model = exif_dict.get("Model")
        datetime_original = exif_dict.get("DateTimeOriginal") or exif_dict.get("DateTime")

        if software_detected:
            risk = "SOFTWARE_EDITING_DETECTED"
            notes = f"Digital editing software fingerprint detected: {detected_software_name}."
        elif camera_make or camera_model:
            risk = "AUTHENTIC_HARDWARE_FINGERPRINT"
            notes = f"Camera hardware metadata found ({camera_make or 'Unknown'} {camera_model or ''})."
        else:
            risk = "PARTIAL_METADATA"
            notes = "Partial EXIF headers present without explicit camera or editing signatures."

        return {
            "hashes": hashes,
            "has_exif": True,
            "software_signature": software or None,
            "software_editing_detected": software_detected,
            "camera_make": str(camera_make) if camera_make else None,
            "camera_model": str(camera_model) if camera_model else None,
            "datetime_original": str(datetime_original) if datetime_original else None,
            "risk_indicator": risk,
            "notes": notes,
            "raw_tags_count": len(exif_dict)
        }


# Global metadata extractor
metadata_extractor = MetadataForensicsExtractor()
