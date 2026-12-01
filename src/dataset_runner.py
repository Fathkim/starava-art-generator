import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SCRIPTS = [
    "batch_image_processing.py",
    "validate_batch_contours.py"
]


def run_script(script_name):
    script_path = BASE_DIR / "src" / script_name

    print("\n" + "=" * 50)
    print(f"RUNNING: {script_name}")
    print("=" * 50)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR
    )

    if result.returncode != 0:
        print(f"\n[FAILED] {script_name}")
        return False

    print(f"\n[SUCCESS] {script_name}")
    return True


def main():
    print("=" * 50)
    print("       DATASET PIPELINE RUNNER")
    print("=" * 50)

    for script in SCRIPTS:
        if not run_script(script):
            print("\nDATASET PIPELINE FAILED")
            return

    print("\n" + "=" * 50)
    print("DATASET PIPELINE COMPLETED")
    print("All images processed and validated.")
    print("Dataset is ready for the next stage.")
    print("=" * 50)


if __name__ == "__main__":
    main()