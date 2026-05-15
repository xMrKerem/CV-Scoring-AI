import json
import joblib
import pandas as pd

from app.utils.text_cleaning import clean_text

quality_model = joblib.load("ml/models/quality_model.pkl")
domain_model = joblib.load("ml/models/domain_model.pkl")


with open("ml/data/real_reports.json", encoding="utf-8") as f:
    data = json.load(f)

df = pd.DataFrame(data)

df["clean_text"] = df["text"].apply(clean_text)

for i in range(10):

    text = df.iloc[i]["clean_text"]

    score = quality_model.predict([text])[0]
    domain = domain_model.predict([text])[0]

    print("\n----- CV -----")
    print(df.iloc[i]["text"])
    print("Predicted score:", score)
    print("Predicted domain:", domain)