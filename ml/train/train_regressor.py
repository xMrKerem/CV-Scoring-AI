import json
import os
import sys
import threading
import time

import joblib
import pandas as pd
from colorama import Fore, Style, init
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from tqdm import tqdm

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.utils.text_cleaning import clean_text

init(autoreset=True)

TOTAL_STEPS = 7


def print_step(step: int, message: str, color: str = Fore.CYAN):
    percent = int((step / TOTAL_STEPS) * 100)
    print(f"{color}[regressor] [{step}/{TOTAL_STEPS}] %{percent} - {message}{Style.RESET_ALL}")


class Spinner:
    def __init__(self, message: str):
        self.message = message
        self._running = False
        self._thread = None

    def _spin(self):
        frames = ["|", "/", "-", "\\"]
        index = 0
        while self._running:
            frame = frames[index % len(frames)]
            print(f"\r{Fore.YELLOW}{self.message} {frame}{Style.RESET_ALL}", end="", flush=True)
            index += 1
            time.sleep(0.12)
        print("\r" + " " * (len(self.message) + 6) + "\r", end="", flush=True)

    def __enter__(self):
        self._running = True
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb):
        self._running = False
        if self._thread:
            self._thread.join()


def load_dataset():
    with open("ml/data/cv/synthetic_cvs.json", encoding="utf-8") as f:
        synthetic = json.load(f)

    try:
        with open("ml/data/cv/real_cvs.json", encoding="utf-8") as f:
            real = json.load(f)
    except Exception:
        real = []

    dataset = synthetic + real
    return [item for item in dataset if item.get("is_cv", True)]


def count_pipeline_parameters(pipeline) -> tuple[int, int]:
    vectorizer = pipeline.named_steps["tfidf"]
    model = pipeline.named_steps["model"]
    feature_count = len(getattr(vectorizer, "vocabulary_", {}) or {})
    parameter_count = 0

    if hasattr(model, "coef_"):
        parameter_count += int(model.coef_.size)
    if hasattr(model, "intercept_"):
        try:
            parameter_count += int(model.intercept_.size)
        except AttributeError:
            parameter_count += 1

    return feature_count, parameter_count


def main():
    print_step(1, "Dataset yükleniyor...", Fore.CYAN)
    data = load_dataset()

    print_step(2, f"Toplam CV kaydı: {len(data)}", Fore.GREEN)
    df = pd.DataFrame(data)

    print_step(3, "Boş metinler ayıklanıyor...", Fore.CYAN)
    df = df[df["text"].astype(str).str.strip().ne("")].copy()

    print_step(4, "Metinler temizleniyor...", Fore.CYAN)
    df["clean_text"] = [
        clean_text(text)
        for text in tqdm(df["text"].tolist(), desc="clean_text", colour="cyan")
    ]
    df = df[df["clean_text"].astype(str).str.strip().ne("")].copy()

    X = df["clean_text"]
    y = df["score"]
    stratify_labels = df["quality"] if "quality" in df.columns else None

    print_step(5, "Train/test ayrılıyor...", Fore.CYAN)
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=stratify_labels,
    )

    print_step(6, "Pipeline oluşturuluyor ve model eğitiliyor...", Fore.MAGENTA)
    pipeline = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                max_features=8000,
                ngram_range=(1, 2),
                min_df=2,
                sublinear_tf=True,
            ),
        ),
        ("model", Ridge(alpha=1.5)),
    ])

    with Spinner("Model eğitimi sürüyor"):
        pipeline.fit(X_train, y_train)

    print_step(7, "Model değerlendiriliyor ve kaydediliyor...", Fore.MAGENTA)
    preds = pipeline.predict(X_test)
    preds = preds.clip(0, 100)

    print(f"{Fore.GREEN}MAE:{Style.RESET_ALL} {mean_absolute_error(y_test, preds)}")
    print(f"{Fore.GREEN}R2 :{Style.RESET_ALL} {r2_score(y_test, preds)}")
    print(f"{Fore.GREEN}Train samples:{Style.RESET_ALL} {len(X_train)}")
    print(f"{Fore.GREEN}Test samples :{Style.RESET_ALL} {len(X_test)}")
    print(f"{Fore.GREEN}Score range  :{Style.RESET_ALL} {float(y.min())} to {float(y.max())}")
    feature_count, parameter_count = count_pipeline_parameters(pipeline)
    print(f"{Fore.GREEN}Feature count:{Style.RESET_ALL} {feature_count}")
    print(f"{Fore.GREEN}Parameter count:{Style.RESET_ALL} {parameter_count}")

    joblib.dump(pipeline, "ml/models/cv/cv_quality_model.pkl")
    print(f"{Fore.GREEN}cv_quality_model.pkl saved{Style.RESET_ALL}")


if __name__ == "__main__":
    main()
