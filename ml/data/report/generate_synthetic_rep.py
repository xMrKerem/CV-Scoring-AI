import json
import os
import random


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..", ".."))
OUTPUT_PATH = os.path.join(BASE_DIR, "ml", "data", "report", "synthetic_reports.json")


GOOD_REPORTS = [
    "Bu hafta log analizi yaptım, güvenlik alarmlarını inceledim ve SIEM üzerinde korelasyon kurallarını gözlemledim.",
    "Backend servislerinde hata senaryolarını test ettim, API akışlarını analiz ettim ve görevleri zamanında tamamladım.",
    "Ağ trafiğini izleyerek temel anomali kontrolleri yaptım ve bulguları danışmanıma raporladım.",
]

WEAK_REPORTS = [
    "Bu hafta ofiste bulundum, genel işleri takip ettim ve verilen işleri not aldım.",
    "Bazı görevler vardı, çoğunu gözlemledim ve süreç hakkında bilgi edindim.",
    "Çay içtim, oturdum, toplantılara girdim ve günü tamamladım.",
]


def main():
    data = []
    for _ in range(150):
        text = random.choice(GOOD_REPORTS)
        data.append({"text": text, "domain": "technical", "score": random.randint(70, 95), "quality": "good"})
    for _ in range(150):
        text = random.choice(WEAK_REPORTS)
        data.append({"text": text, "domain": "unclear", "score": random.randint(15, 50), "quality": "weak"})

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print(f"{len(data)} örnek üretildi -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
