import os
import sys
import re
import joblib
from typing import Dict, Any, List

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.utils.text_cleaning import apply_semantic_aliases, clean_text, fold_text_for_matching, repair_common_mojibake
from app.utils.pdf_parser import extract_text_from_pdf_bytes

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MODEL_PATH = os.path.join(BASE_DIR, "ml", "models", "cv", "cv_quality_model.pkl")
DOMAIN_MODEL_PATH = os.path.join(BASE_DIR, "ml", "models", "cv", "cv_domain_model.pkl")

def _safe_load_model(path: str, required: bool = False):
    if not os.path.exists(path):
        if required:
            raise FileNotFoundError(f"Model file not found: {path}")
        return None
    if os.path.getsize(path) == 0:
        if required:
            raise ValueError(f"Model file is empty: {path}")
        return None
    try:
        return joblib.load(path)
    except Exception as exc:
        if required:
            raise RuntimeError(f"Required model could not be loaded: {path}") from exc
        return None

model = _safe_load_model(MODEL_PATH, required=True)
domain_model = _safe_load_model(DOMAIN_MODEL_PATH, required=False)

DOMAIN_KEYWORDS = {
    "cybersecurity": [
        "siem", "soc", "log", "güvenlik", "pentest", "zafiyet",
        "wireshark", "firewall", "ids", "ips", "owasp", "siber",
        "metasploit", "burp", "nmap", "kali"
    ],
    "software": [
        "node", "nodejs", "express", "api", "mongodb", "frontend",
        "backend", "svelte", "react", "typescript", "javascript",
        "jwt", "rest", "microservice", "docker", "redis", "nextjs",
        "fastapi", "web", "fullstack", "full", "stack"
    ],
    "ai": [
        "python", "tensorflow", "pytorch", "opencv", "makine",
        "öğrenmesi", "yapay", "zeka", "görüntü", "nlp", "tfidf",
        "scikitlearn", "pandas", "numpy", "model"
    ],
    "embedded": [
        "stm32", "rtos", "gömülü", "fpga", "vhdl", "verilog",
        "uart", "spi", "i2c", "arm", "firmware", "embedded",
        "can", "mikrodenetleyici"
    ],
    "office": [
        "excel", "word", "powerpoint", "sunum", "raporlama",
        "ofis", "mail", "düzenleme", "evrak", "doküman"
    ]
}

KEYWORD_BLACKLIST = {
    "ve", "veya", "bir", "için", "olan", "olarak", "gibi", "çok",
    "daha", "ilgili", "alan", "üzere", "görev", "aldım", "yaptım",
    "ettim", "bulunan", "öğrenciyim", "teknoloji", "kendimi",
    "çalıştım", "çalışmalar", "projeler", "deneyim", "eğitim",
    "iletişim", "referans", "yabancı", "dil", "özellikler",
    "sertifikalar", "bağlantılar", "profil", "özeti", "özet",
    "ad", "soyad", "telefon", "email", "mail", "adres", "şehir",
    "cv", "resume", "curriculum", "vitae", "sayfa", "diğer",
    "geçiniz", "göre", "aşağıdaki", "soruları", "soru", "cevap",
    "2025", "2024", "2023"
}

CV_STRONG_SIGNALS = [
    "github",
    "linkedin",
    "@",
    "gno",
    "agno",
    "genel not ortalaması",
    "not ortalaması",
    "gpo",
    "eğitim",
    "egitim",
    "teknik yetenekler",
    "deneyim",
    "projeler",
    "sertifikalar",
    "referans",
    "yabancı dil"
]


CERTIFICATE_KEYWORDS = {
    "general": [
        "sertifika", "sertifikalar", "certificate", "certification",
        "kurs", "egitim", "eğitim", "bootcamp", "akademi"
    ],
    "cybersecurity": [
        "btk akademi", "security+", "ceh", "ejpt", "owasp",
        "tryhackme", "hack the box", "ccna", "wireshark", "nmap",
        "burp suite", "metasploit", "kali linux"
    ],
    "software": [
        "aws", "azure", "gcp", "google cloud", "oracle",
        "docker certified", "cka", "ckad", "azure fundamentals",
        "aws certified", "google associate cloud engineer"
    ],
    "ai": [
        "machine learning", "deep learning", "tensorflow", "pytorch",
        "python", "data science", "nlp", "opencv", "scikit-learn"
    ],
    "embedded": [
        "stm32", "embedded", "gömülü", "rtos", "uart", "spi", "i2c",
        "pcb", "verilog", "vhdl"
    ]
}

HIGH_VALUE_CERTIFICATIONS = {
    "cybersecurity": [
        "security+",
        "ceh",
        "ejpt",
        "ccna",
        "cisco networking academy",
        "tryhackme",
        "hack the box",
        "btk akademi",
        "kamu siber güvenliği derneği",
        "siem temelleri",
    ],
    "software": [
        "aws",
        "azure",
        "google cloud",
        "oracle",
        "docker",
        "kubernetes",
        "meta frontend",
        "google android",
    ],
    "ai": [
        "tensorflow",
        "pytorch",
        "google data analytics",
        "machine learning specialization",
        "deep learning specialization",
    ],
    "embedded": [
        "stm32",
        "arm",
        "autocad electrical",
        "altium",
    ],
}

NON_CV_PATTERNS = [
    "başvuru formu",
    "araştırma önerisi formu",
    "programı",
    "doğru cevap",
    "diğer sayfaya geçiniz",
    "diger sayfaya geciniz",
    "soru sayısı",
    "cevaplayacağınız toplam soru sayısı",
    "test bitti",
    "ölçme seçme ve yerleştirme merkezi",
    "olcme secme ve yerlestirme merkezi",
    "risk yönetimi tablosu",
    "çalışma takvimi",
    "araştırma olanakları tablosu",
    "ek 1 kaynaklar",
]

PROJECT_HEADER_MARKERS = [
    "projeler",
    "project",
    "projects",
    "project experience",
]

SECTION_STOP_MARKERS = [
    "referans",
    "references",
    "yabancı dil",
    "yabanci dil",
    "sertifikalar",
    "certificate",
    "egitim",
    "eğitim",
    "deneyim",
    "experience",
    "iletisim",
    "iletişim",
]

PROJECT_ACTION_VERBS = [
    "geliştirdim", "tasarladım", "uyguladım", "entegre ettim",
    "test ettim", "iyileştirdim", "kurguladım", "kodladım",
    "yapıyorum", "çalıştım", "üstlendim", "görev aldım",
    "aktif rol aldım", "katkı sağladım", "yönettim",
    "build", "developed", "implemented", "designed", "tested",
    "optimized", "integrated", "built"
]

GITHUB_PATTERN = r"github\.com(?:[ /][a-z0-9._-]+){1,4}"


def normalize_for_matching(text: str) -> str:
    text = repair_common_mojibake(text)
    text = apply_semantic_aliases(text)
    text = fold_text_for_matching(text)
    text = text.replace("node.js", "nodejs")
    text = text.replace("next.js", "nextjs")
    text = text.replace("c#", "csharp")
    text = text.replace(".net", "dotnet")
    text = text.replace("scikit-learn", "scikitlearn")
    text = text.replace("rest api", "rest_api")
    text = text.replace("machine_learning", "machinelearning")
    text = text.replace("computer_vision", "computervision")
    text = text.replace("account_management", "accountmanagement")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def tokenize(text: str) -> List[str]:
    return [token for token in text.split() if token.strip()]


def tokenize_preserving_turkish(text: str) -> List[str]:
    repaired = repair_common_mojibake(text.lower())
    repaired = apply_semantic_aliases(repaired)
    repaired = repaired.replace("node.js", "nodejs")
    repaired = repaired.replace("next.js", "nextjs")
    repaired = re.sub(r"[^\wçğıöşüÇĞİÖŞÜ#.+-]+", " ", repaired, flags=re.UNICODE)
    return [token for token in repaired.split() if token.strip()]


def detect_keywords(cleaned_text: str, top_k: int = 10) -> List[str]:
    words = tokenize_preserving_turkish(cleaned_text)

    freq = {}

    for word in words:
        if len(word) < 3:
            continue
        if word.isdigit():
            continue
        if normalize_for_matching(word) in {normalize_for_matching(item) for item in KEYWORD_BLACKLIST}:
            continue
        if re.fullmatch(r"\d+[a-z]*", word):
            continue
        freq[word] = freq.get(word, 0) + 1

    sorted_words = sorted(freq.items(), key=lambda x: (-x[1], x[0]))
    return [w for w, _ in sorted_words[:top_k]]


def detect_domain(cleaned_text: str) -> str:
    normalized = normalize_for_matching(cleaned_text)
    tokens = tokenize(normalized)
    token_set = set(tokens)

    scores = {}

    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if " " in kw:
                if kw in normalized:
                    score += 2
            else:
                if kw in token_set:
                    score += 2
                elif kw in normalized:
                    score += 1
        scores[domain] = score

    best_domain = max(scores, key=scores.get)

    if scores[best_domain] == 0:
        return "unclear"

    return best_domain


def predict_domain_with_model(cleaned_text: str) -> str:
    if domain_model is None:
        return "unknown"
    try:
        return str(domain_model.predict([cleaned_text])[0])
    except Exception:
        return "unknown"


def estimate_cv_signal_strength(raw_text: str, cleaned_text: str) -> int:
    combined = f"{raw_text.lower()} {cleaned_text.lower()}"
    score = 0

    for signal in CV_STRONG_SIGNALS:
        if signal in combined:
            score += 1

    return score


def assess_document_type(raw_text: str, cleaned_text: str) -> Dict[str, Any]:
    normalized = normalize_for_matching(f"{raw_text} {cleaned_text}")
    cv_signal_strength = estimate_cv_signal_strength(raw_text, cleaned_text)
    model_domain = predict_domain_with_model(cleaned_text)
    non_cv_matches = [pattern for pattern in NON_CV_PATTERNS if normalize_for_matching(pattern) in normalized]

    is_non_cv = False

    if model_domain == "none":
        is_non_cv = True

    if len(non_cv_matches) >= 2:
        is_non_cv = True

    if len(non_cv_matches) >= 1 and cv_signal_strength < 2:
        is_non_cv = True

    return {
        "is_non_cv": is_non_cv,
        "model_domain": model_domain,
        "non_cv_matches": non_cv_matches,
        "cv_signal_strength": cv_signal_strength,
    }


def is_certificate_headerish(text: str) -> bool:
    normalized = normalize_for_matching(text)
    compact = re.sub(r"[^a-z]", "", normalized)

    header_markers = [
        "sertifika",
        "sertifikalar",
        "certificate",
        "certification",
        "certificates",
    ]

    if any(marker in normalized for marker in header_markers):
        return True

    return any(marker in compact for marker in header_markers)


def is_project_headerish(text: str) -> bool:
    normalized = normalize_for_matching(text)
    compact = re.sub(r"[^a-z]", "", normalized)
    if any(marker in normalized for marker in PROJECT_HEADER_MARKERS):
        return True
    return any(marker.replace(" ", "") in compact for marker in PROJECT_HEADER_MARKERS)


def extract_certificate_context(raw_text: str, cleaned_text: str) -> str:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    contexts: List[str] = []
    context_lines: List[str] = []
    capture_window = 0

    for line in lines:
        if is_certificate_headerish(line):
            if context_lines:
                contexts.append(clean_text(" ".join(context_lines)))
                context_lines = []
            capture_window = 12
            context_lines.append(line)
            continue

        if capture_window > 0:
            context_lines.append(line)
            capture_window -= 1

    if context_lines:
        contexts.append(clean_text(" ".join(context_lines)))

    if contexts:
        return normalize_for_matching(max(contexts, key=len))

    normalized_cleaned = normalize_for_matching(cleaned_text)
    for marker in ["sertifika", "sertifikalar", "certificate", "certification"]:
        idx = normalized_cleaned.rfind(marker)
        if idx == -1:
            continue
        end = len(normalized_cleaned)
        for stop_marker in SECTION_STOP_MARKERS:
            stop_idx = normalized_cleaned.find(stop_marker, idx + len(marker))
            if stop_idx != -1:
                end = min(end, stop_idx)
        snippet = normalized_cleaned[idx:end].strip()
        if snippet:
            return snippet

    return ""


def extract_project_context(raw_text: str, cleaned_text: str) -> str:
    normalized_cleaned = normalize_for_matching(cleaned_text)
    github_matches = list(re.finditer(GITHUB_PATTERN, normalized_cleaned))
    github_contexts: List[str] = []

    for match in github_matches:
        start = max(0, match.start() - 120)
        end = min(len(normalized_cleaned), match.end() + 520)
        github_contexts.append(normalized_cleaned[start:end].strip())

    if github_contexts:
        ranked_contexts = sorted(
            github_contexts,
            key=lambda text: (
                sum(1 for verb in PROJECT_ACTION_VERBS if verb in text),
                sum(
                    1
                    for domain_keywords in DOMAIN_KEYWORDS.values()
                    for keyword in domain_keywords
                    if normalize_for_matching(keyword) in text
                ),
                len(text),
            ),
            reverse=True,
        )
        return " ".join(dict.fromkeys(ranked_contexts[:2]))

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    contexts: List[str] = []
    context_lines: List[str] = []
    capture_window = 0

    for line in lines:
        if is_project_headerish(line):
            if context_lines:
                contexts.append(clean_text(" ".join(context_lines)))
                context_lines = []
            capture_window = 18
            context_lines.append(line)
            continue

        if capture_window > 0:
            context_lines.append(line)
            capture_window -= 1

    if context_lines:
        contexts.append(clean_text(" ".join(context_lines)))

    if contexts:
        ranked_contexts = sorted(
            contexts,
            key=lambda text: (
                text.count("github.com"),
                sum(1 for verb in PROJECT_ACTION_VERBS if verb in normalize_for_matching(text)),
                len(text),
            ),
            reverse=True,
        )
        return normalize_for_matching(ranked_contexts[0])

    for marker in PROJECT_HEADER_MARKERS:
        idx = normalized_cleaned.rfind(marker)
        if idx == -1:
            continue
        start = max(0, idx)
        end = min(len(normalized_cleaned), idx + 900)
        snippet = normalized_cleaned[start:end].strip()
        if snippet:
            return snippet

    return ""


def detect_project_signals(raw_text: str, cleaned_text: str, domain: str) -> Dict[str, Any]:
    combined = normalize_for_matching(f"{raw_text} {cleaned_text}")
    project_context = extract_project_context(raw_text, cleaned_text)
    context = project_context

    action_matches = [
        verb for verb in PROJECT_ACTION_VERBS if context and normalize_for_matching(verb) in context
    ]
    domain_matches = []

    for keyword in DOMAIN_KEYWORDS.get(domain, []):
        if context and normalize_for_matching(keyword) in context:
            domain_matches.append(keyword)

    github_links = re.findall(GITHUB_PATTERN, context) if context else []

    return {
        "has_project_section": bool(project_context) or any(marker in combined for marker in PROJECT_HEADER_MARKERS) or bool(github_links),
        "context_found": bool(project_context),
        "action_matches": list(dict.fromkeys(action_matches)),
        "domain_matches": list(dict.fromkeys(domain_matches)),
        "github_links": list(dict.fromkeys(github_links)),
    }


def compute_project_boost(project_signals: Dict[str, Any]) -> float:
    boost = 0.0
    action_count = len(project_signals["action_matches"])
    domain_count = len(project_signals["domain_matches"])
    github_count = len(project_signals["github_links"])

    if project_signals["has_project_section"]:
        boost += 2.0
    if github_count and action_count >= 1:
        boost += min(3.0, github_count * 1.0)
    if action_count:
        boost += min(4.0, action_count * 1.25)
    if domain_count:
        boost += min(4.0, domain_count * 0.75)

    if action_count == 0:
        boost = min(boost, 4.0)
    elif action_count == 1 and domain_count <= 2:
        boost = min(boost, 5.5)

    return boost


def detect_certificate_signals(raw_text: str, cleaned_text: str, domain: str) -> Dict[str, Any]:
    combined = normalize_for_matching(f"{raw_text} {cleaned_text}")
    certificate_context = extract_certificate_context(raw_text, cleaned_text)
    general_matches = []
    domain_matches = []
    high_value_matches = []

    for keyword in CERTIFICATE_KEYWORDS["general"]:
        if normalize_for_matching(keyword) in combined:
            general_matches.append(keyword)

    for keyword in CERTIFICATE_KEYWORDS.get(domain, []):
        normalized_keyword = normalize_for_matching(keyword)
        if certificate_context and normalized_keyword in certificate_context:
            domain_matches.append(keyword)
        elif not certificate_context and normalized_keyword in combined and (
            "akademi" in combined or "academy" in combined or "sertifika" in combined
        ):
            domain_matches.append(keyword)

    for keyword in HIGH_VALUE_CERTIFICATIONS.get(domain, []):
        normalized_keyword = normalize_for_matching(keyword)
        if certificate_context and normalized_keyword in certificate_context:
            high_value_matches.append(keyword)
        elif normalized_keyword in combined:
            high_value_matches.append(keyword)

    return {
        "has_certificate_section": any(
            marker in combined for marker in ["sertifika", "sertifikalar", "certificate", "certification"]
        ),
        "general_matches": list(dict.fromkeys(general_matches)),
        "domain_matches": list(dict.fromkeys(domain_matches)),
        "high_value_matches": list(dict.fromkeys(high_value_matches)),
        "context_found": bool(certificate_context),
    }


def compute_certificate_boost(certificate_signals: Dict[str, Any]) -> float:
    boost = 0.0

    if certificate_signals["has_certificate_section"]:
        boost += 2.0

    general_count = len(certificate_signals["general_matches"])
    domain_count = len(certificate_signals["domain_matches"])
    high_value_count = len(certificate_signals["high_value_matches"])

    if general_count:
        boost += min(2.0, general_count * 0.5)

    if domain_count == 1:
        boost += 1.5
    elif domain_count == 2:
        boost += 3.0
    elif domain_count >= 3:
        boost += 4.5

    if high_value_count == 1:
        boost += 1.5
    elif high_value_count == 2:
        boost += 2.5
    elif high_value_count >= 3:
        boost += 4.0

    return boost


def score_label(score: float) -> str:
    if score >= 85:
        return "high"
    if score >= 65:
        return "medium"
    return "low"


def calibrate_quality_score(
    raw_score: float,
    cleaned_text: str,
    raw_text: str,
    keywords: List[str],
    domain: str
) -> float:
    score = raw_score
    normalized = normalize_for_matching(cleaned_text)
    token_count = len(tokenize(normalized))
    cv_signal_strength = estimate_cv_signal_strength(raw_text, cleaned_text)
    keyword_count = len(keywords)
    certificate_signals = detect_certificate_signals(raw_text, cleaned_text, domain)
    project_signals = detect_project_signals(raw_text, cleaned_text, domain)

    tech_signal_count = 0
    if domain in DOMAIN_KEYWORDS:
        for keyword in DOMAIN_KEYWORDS[domain]:
            if " " in keyword and keyword in normalized:
                tech_signal_count += 1
            elif keyword in normalized:
                tech_signal_count += 1

    if cv_signal_strength >= 2 and token_count >= 80 and keyword_count >= 5 and tech_signal_count >= 3:
        score = max(score, 35.0)
    if cv_signal_strength >= 3 and token_count >= 120 and keyword_count >= 6 and tech_signal_count >= 4:
        score = max(score, 45.0)
    if cv_signal_strength >= 4 and token_count >= 160 and keyword_count >= 7 and tech_signal_count >= 5:
        score = max(score, 52.0)

    score += compute_certificate_boost(certificate_signals)
    score += compute_project_boost(project_signals)

    certificate_domain_count = len(certificate_signals["domain_matches"])
    high_value_count = len(certificate_signals["high_value_matches"])
    project_domain_count = len(project_signals["domain_matches"])
    project_action_count = len(project_signals["action_matches"])

    if domain == "cybersecurity" and certificate_domain_count >= 4:
        score = max(score, 68.0)
    if domain == "cybersecurity" and certificate_domain_count >= 6 and high_value_count >= 2:
        score = max(score, 72.0)
    if certificate_domain_count >= 4 and high_value_count >= 3:
        score = max(score, 70.0)

    if project_signals["has_project_section"] and project_domain_count >= 4 and project_action_count >= 2:
        score = max(score, 70.0)
    if project_signals["has_project_section"] and project_domain_count >= 6 and project_action_count >= 3:
        score = max(score, 75.0)
    if not project_signals["has_project_section"] and cv_signal_strength >= 3 and tech_signal_count >= 4:
        score -= 6.0
    elif project_signals["has_project_section"] and project_domain_count < 2 and project_action_count < 1:
        score -= 3.0

    if project_domain_count < 4 or project_action_count < 2:
        score = min(score, 82.0)
    if project_domain_count < 6 or project_action_count < 3 or tech_signal_count < 6:
        score = min(score, 88.0)
    if domain == "cybersecurity" and project_domain_count < 5:
        score = min(score, 84.0)

    return round(max(0.0, min(100.0, score)), 2)


def build_flags(score: float, cleaned_text: str, raw_text: str) -> List[str]:
    flags = []

    if len(cleaned_text.split()) < 20:
        flags.append("LOW_TEXT_CONTENT")

    if score < 50:
        flags.append("LOW_TECHNICAL_CONTENT")

    generic_patterns = [
        "görev aldım", "destek oldum", "yardım ettim", "raporlama yaptım"
    ]
    generic_count = sum(1 for pattern in generic_patterns if pattern in cleaned_text)
    if generic_count >= 2:
        flags.append("GENERIC_EXPRESSION_HEAVY")

    cv_signal_strength = estimate_cv_signal_strength(raw_text, cleaned_text)
    if cv_signal_strength < 2:
        flags.append("WEAK_CV_STRUCTURE_SIGNAL")

    return flags


def apply_non_cv_penalty(score: float, doc_type_info: Dict[str, Any]) -> float:
    if not doc_type_info["is_non_cv"]:
        return score

    if len(doc_type_info["non_cv_matches"]) >= 3:
        return min(score, 8.0)

    return min(score, 15.0)


def build_score_explanations(
    score: float,
    quality: str,
    cleaned_text: str,
    raw_text: str,
    keywords: List[str],
    domain: str,
    flags: List[str],
    doc_type_info: Dict[str, Any]
) -> List[str]:
    explanations: List[str] = []
    normalized = normalize_for_matching(cleaned_text)
    tokens = tokenize(normalized)
    token_count = len(tokens)
    token_set = set(tokens)
    cv_signal_strength = estimate_cv_signal_strength(raw_text, cleaned_text)
    matched_domain_keywords = []
    certificate_signals = detect_certificate_signals(raw_text, cleaned_text, domain)
    project_signals = detect_project_signals(raw_text, cleaned_text, domain)

    explanations.append(
        f"CV teknik içerik skoru {score}/100 olarak hesaplandı; genel seviye {quality}."
    )

    if doc_type_info["is_non_cv"]:
        examples = ", ".join(doc_type_info["non_cv_matches"][:3])
        explanations.append(
            "Belge CV olarak görünmüyor; form/sınav/proje dokümanı kalıpları tespit edildi"
            + (f" ({examples})." if examples else ".")
        )
        return explanations

    if keywords:
        explanations.append(
            f"Skoru destekleyen öne çıkan anahtar kelimeler: {', '.join(keywords[:5])}."
        )

    if domain in DOMAIN_KEYWORDS:
        for keyword in DOMAIN_KEYWORDS[domain]:
            normalized_keyword = normalize_for_matching(keyword)
            if " " in normalized_keyword and normalized_keyword in normalized:
                matched_domain_keywords.append(keyword)
            elif normalized_keyword in token_set or normalized_keyword in normalized:
                matched_domain_keywords.append(keyword)

        if matched_domain_keywords:
            explanations.append(
                f"Tahmini alan {domain}; çünkü metinde {', '.join(matched_domain_keywords[:5])} gibi alan sinyalleri bulundu."
            )

    positives = []
    if token_count >= 40:
        positives.append(f"yeterli içerik uzunluğu ({token_count} token)")
    if cv_signal_strength >= 2:
        positives.append(f"CV yapısı sinyali güçlü ({cv_signal_strength})")
    if "github" in normalized or "linkedin" in normalized:
        positives.append("profil veya proje bağlantıları mevcut")
    if any(
        tech in token_set
        for tech in ["python", "javascript", "typescript", "nodejs", "react", "api", "docker", "java", "csharp"]
    ):
        positives.append("teknoloji ve beceri isimleri açıkça yazılmış")

    if certificate_signals["has_certificate_section"] or certificate_signals["domain_matches"]:
        examples = certificate_signals["domain_matches"][:3] or certificate_signals["general_matches"][:2]
        examples_text = f" ({', '.join(examples)})" if examples else ""
        positives.append("alana ilgili sertifika/eÄŸitim sinyalleri mevcut" + examples_text)
    elif certificate_signals["general_matches"]:
        positives.append("sertifika/eÄŸitim bÃ¶lÃ¼mÃ¼ mevcut")
    if certificate_signals["high_value_matches"]:
        high_value_examples = ", ".join(certificate_signals["high_value_matches"][:3])
        positives.append("bilinen/güçlü sertifikalar bulundu" + f" ({high_value_examples})")
    if project_signals["has_project_section"]:
        project_examples = ", ".join(project_signals["domain_matches"][:3])
        project_suffix = f" ({project_examples})" if project_examples else ""
        positives.append("proje bölümü teknik ve somut katkı sinyali taşıyor" + project_suffix)

    if positives:
        explanations.append("Pozitif etkiler: " + ", ".join(positives[:4]) + ".")

    negatives = []
    if "LOW_TEXT_CONTENT" in flags:
        negatives.append("çıkarılan metin kısa kaldı")
    if "LOW_TECHNICAL_CONTENT" in flags:
        negatives.append("teknik içerik yoğunluğu düşük kaldı")
    if "GENERIC_EXPRESSION_HEAVY" in flags:
        negatives.append("ifadeler fazla genel kaldı")
    if "WEAK_CV_STRUCTURE_SIGNAL" in flags:
        negatives.append("CV yapısını gösteren sinyaller zayıf")
    if token_count < 40:
        negatives.append(f"analiz edilen içerik sınırlı ({token_count} token)")
    if score < 65:
        negatives.append("teknik içerik seviyesi güçlü bir teknik CV için hâlâ düşük")
    if len(set(keywords)) < 6:
        negatives.append("öne çıkan teknik kelime çeşitliliği sınırlı")
    if 0 < len(set(matched_domain_keywords)) < 4:
        negatives.append("alanı destekleyen teknik terim sayısı sınırlı")
    if not re.search(r"\b\d+[%+x]?\b", normalized):
        negatives.append("ölçülebilir çıktı veya başarı metrikleri az")
    if not any(
        tech in token_set
        for tech in ["docker", "sql", "postgresql", "mysql", "redis", "aws", "azure", "kubernetes", "fastapi", "django"]
    ):
        negatives.append("teknoloji yığını genişliğini gösteren ek araçlar az")
    if not project_signals["has_project_section"]:
        negatives.append("proje bölümü görünür değil")
    elif len(project_signals["domain_matches"]) < 3 or len(project_signals["action_matches"]) < 2:
        negatives.append("proje anlatımı yeterince somut ve teknik değil")

    if negatives:
        explanations.append(
            "Skoru aşağı çeken noktalar: " + ", ".join(dict.fromkeys(negatives)) + "."
        )

    return explanations


def analyze_pdf(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    if model is None:
        raise ValueError("CV kalite modeli yüklenemedi. Lütfen CV modelini yeniden eğitin.")

    raw_text = extract_text_from_pdf_bytes(file_bytes)

    if not raw_text:
        raise ValueError("PDF içinden metin çıkarılamadı.")

    cleaned = clean_text(raw_text)

    if not cleaned:
        raise ValueError("Temizleme sonrası analiz edilecek metin kalmadı.")

    keywords = detect_keywords(cleaned)
    domain = detect_domain(cleaned)
    certificate_signals = detect_certificate_signals(raw_text, cleaned, domain)
    project_signals = detect_project_signals(raw_text, cleaned, domain)
    doc_type_info = assess_document_type(raw_text, cleaned)
    predicted_score = float(model.predict([cleaned])[0])
    predicted_score = calibrate_quality_score(
        predicted_score, cleaned, raw_text, keywords, domain
    )
    predicted_score = apply_non_cv_penalty(predicted_score, doc_type_info)
    flags = build_flags(predicted_score, cleaned, raw_text)
    if doc_type_info["is_non_cv"]:
        flags = list(dict.fromkeys(flags + ["NON_CV_DOCUMENT"]))
    quality = score_label(predicted_score)
    explanations = build_score_explanations(
        predicted_score, quality, cleaned, raw_text, keywords, domain, flags, doc_type_info
    )

    print("\n=== RAW TEXT START ===")
    print(raw_text)
    print("=== RAW TEXT END ===\n")
    print("\n=== CLEANED TEXT START ===")
    print(cleaned)
    print("=== CLEANED TEXT END ===\n")
    print("KEYWORDS:", keywords)
    print("DOMAIN:", domain)
    print("SCORE:", predicted_score)

    return {
        "status": "ok",
        "summary": f"Rapor analiz edildi. Teknik içerik seviyesi: {quality}. Tahmini alan: {domain}.",
        "keywords": keywords,
        "competencies": [
            {"name": "Technical Content Score", "score": predicted_score}
        ],
        "explanations": explanations,
        "flags": flags,
        "meta": {
            "source": "model",
            "filename": repair_common_mojibake(filename),
            "domain": domain,
            "quality_label": quality,
            "raw_text_length": len(raw_text),
            "cleaned_text_length": len(cleaned),
            "cv_signal_strength": estimate_cv_signal_strength(raw_text, cleaned),
            "document_type_model_domain": doc_type_info["model_domain"],
            "non_cv_match_count": len(doc_type_info["non_cv_matches"]),
            "non_cv_matches": doc_type_info["non_cv_matches"][:5],
            "is_non_cv_document": doc_type_info["is_non_cv"],
            "project_section_found": project_signals["has_project_section"],
            "project_context_found": project_signals["context_found"],
            "project_action_match_count": len(project_signals["action_matches"]),
            "project_domain_match_count": len(project_signals["domain_matches"]),
            "project_github_link_count": len(project_signals["github_links"]),
            "project_action_matches": project_signals["action_matches"][:5],
            "project_matches": project_signals["domain_matches"][:5],
            "project_score_boost": compute_project_boost(project_signals),
            "certificate_section_found": certificate_signals["has_certificate_section"],
            "certificate_context_found": certificate_signals["context_found"],
            "certificate_general_match_count": len(certificate_signals["general_matches"]),
            "certificate_domain_match_count": len(certificate_signals["domain_matches"]),
            "certificate_high_value_match_count": len(certificate_signals["high_value_matches"]),
            "certificate_matches": certificate_signals["domain_matches"] or certificate_signals["general_matches"],
            "certificate_high_value_matches": certificate_signals["high_value_matches"],
            "certificate_score_boost": compute_certificate_boost(certificate_signals),
        }
    }
