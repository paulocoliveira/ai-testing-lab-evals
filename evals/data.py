from pathlib import Path
import yaml

BASE_DIR = Path(__file__).resolve().parent

def load_cases():
    return yaml.safe_load((BASE_DIR / "cases.yaml").read_text(encoding="utf-8"))["cases"]

def load_calibration_samples():
    return yaml.safe_load((BASE_DIR / "calibration_samples.yaml").read_text(encoding="utf-8"))["samples"]
