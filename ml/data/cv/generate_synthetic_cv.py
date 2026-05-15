import json
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..", "..")))

from ml.data.generate_synthetic import generate_dataset


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..", ".."))
OUTPUT_PATH = os.path.join(BASE_DIR, "ml", "data", "cv", "synthetic_cvs.json")


def main():
    data = generate_dataset(total_samples=3500, negative_ratio=0.30)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    print(f"{len(data)} örnek üretildi -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
