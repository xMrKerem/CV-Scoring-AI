import os
import sys
from typing import Any, Dict, List

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.utils.pdf_parser import extract_text_from_pdf_bytes
from app.utils.text_cleaning import clean_text


REPORT_DOMAIN_HINTS = {
    "software": ["api", "backend", "frontend", "node", "express", "mongodb", "svelte"],
    "cybersecurity": ["siem", "zafiyet", "owasp", "pentest", "log", "güvenlik", "siber"],
    "ai": ["model", "python", "tensorflow", "pytorch", "veri", "makine öğrenmesi"],
    "embedded": ["stm32", "uart", "spi", "i2c", "gömülü", "firmware"],
}


def _detect_report_domain(cleaned_text: str) -> str:
    lowered = cleaned_text.lower()
    best_domain = "unclear"
    best_score = 0

    for domain, hints in REPORT_DOMAIN_HINTS.items():
        score = sum(1 for hint in hints if hint in lowered)
        if score > best_score:
            best_domain = domain
            best_score = score

    return best_domain


def analyze_pdf(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    raw_text = extract_text_from_pdf_bytes(file_bytes)
    if not raw_text:
        raise ValueError("PDF içinden metin çıkarılamadı.")

    cleaned = clean_text(raw_text)
    if not cleaned:
        raise ValueError("Temizleme sonrası analiz edilecek metin kalmadı.")

    token_count = len(cleaned.split())
    domain = _detect_report_domain(cleaned)
    domain_signal = min(100.0, float(sum(1 for hint in REPORT_DOMAIN_HINTS.get(domain, []) if hint in cleaned) * 12))
    content_signal = min(100.0, float(token_count / 4))

    signals: List[Dict[str, Any]] = [
        {"name": "Report Content Density", "score": round(content_signal, 2)},
        {"name": "Domain Alignment", "score": round(domain_signal, 2)},
    ]

    explanations = [
        f"Rapor metni analiz edildi; tahmini teknik alan {domain}.",
        f"Metin yoğunluğu yaklaşık {token_count} token olarak hesaplandı.",
        "Bu servis şu an rapor analizi için başlangıç seviyesinde iskelet mantık kullanıyor.",
    ]

    flags = []
    if token_count < 80:
        flags.append("LOW_REPORT_CONTENT")
    if domain == "unclear":
        flags.append("UNCLEAR_REPORT_DOMAIN")

    return {
        "status": "ok",
        "summary": f"Rapor analiz edildi. Tahmini alan: {domain}.",
        "report_type": "internship_report",
        "signals": signals,
        "explanations": explanations,
        "flags": flags,
        "meta": {
            "source": "report_service",
            "filename": filename,
            "domain": domain,
            "raw_text_length": len(raw_text),
            "cleaned_text_length": len(cleaned),
            "token_count": token_count,
        },
    }
