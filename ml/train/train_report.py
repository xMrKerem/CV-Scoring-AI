import json
import os

import joblib


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
REPORT_MODEL_DIR = os.path.join(BASE_DIR, "ml", "models", "report")
REPORT_DATA_PATH = os.path.join(BASE_DIR, "ml", "data", "report", "synthetic_reports.json")


def main():
    os.makedirs(REPORT_MODEL_DIR, exist_ok=True)

    if not os.path.exists(REPORT_DATA_PATH):
        with open(REPORT_DATA_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)

    joblib.dump({"status": "placeholder"}, os.path.join(REPORT_MODEL_DIR, "report_quality_model.pkl"))
    joblib.dump({"status": "placeholder"}, os.path.join(REPORT_MODEL_DIR, "anomaly_detection.pkl"))
    print("report_quality_model.pkl saved")
    print("anomaly_detection.pkl saved")
    print("Feature count: 0")
    print("Parameter count: 0 (placeholder model)")


if __name__ == "__main__":
    main()
