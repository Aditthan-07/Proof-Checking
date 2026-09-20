"""
Environment & Dependency Verification Utility for Proof Checking Forensics System.
Checks availability of PyTorch, CUDA acceleration, torchvision, and image utilities.
"""

import sys
import platform

def run_verification():
    print("=" * 60)
    print(" Proof Checking - Forensic Environment Verification")
    print("=" * 60)
    print(f"Platform: {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python: {sys.version.split()[0]}")

    checks = []

    # 1. PyTorch & Acceleration
    try:
        import torch
        cuda_avail = torch.cuda.is_available()
        device_name = torch.cuda.get_device_name(0) if cuda_avail else "CPU"
        checks.append(("PyTorch", f"v{torch.__version__} (Accelerator: {device_name})", True))
    except ImportError as e:
        checks.append(("PyTorch", str(e), False))

    # 2. Torchvision
    try:
        import torchvision
        checks.append(("Torchvision", f"v{torchvision.__version__}", True))
    except ImportError as e:
        checks.append(("Torchvision", str(e), False))

    # 3. Pillow
    try:
        import PIL
        checks.append(("Pillow", f"v{PIL.__version__}", True))
    except ImportError as e:
        checks.append(("Pillow", str(e), False))

    # 4. Sentence Transformers
    try:
        import sentence_transformers
        checks.append(("SentenceTransformers", f"v{sentence_transformers.__version__}", True))
    except ImportError as e:
        checks.append(("SentenceTransformers", str(e), False))

    print("\nDependency Check Results:")
    all_passed = True
    for name, detail, passed in checks:
        status = "[OK]" if passed else "[MISSING]"
        if not passed:
            all_passed = False
        print(f"  {status:<10} {name:<22} : {detail}")

    print("=" * 60)
    if all_passed:
        print("System is fully configured for forensics analysis.")
    else:
        print("Install missing dependencies with: pip install -r requirements.txt")
    print("=" * 60)
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(run_verification())
