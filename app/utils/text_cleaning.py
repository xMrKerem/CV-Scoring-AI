import re
from typing import List, Tuple

SPECIAL_STOPWORDS: List[str] = [
    "ve",
    "veya",
    "bir",
    "icin",
    "rapor",
    "staj",
    "gun",
    "gunluk",
]

MOJIBAKE_REPLACEMENTS = {
    "Ã§": "\u00e7",
    "ÄŸ": "\u011f",
    "Ä±": "\u0131",
    "Ã¶": "\u00f6",
    "ÅŸ": "\u015f",
    "Ã¼": "\u00fc",
    "Ã‡": "\u00c7",
    "Äž": "\u011e",
    "Ä°": "\u0130",
    "Ã–": "\u00d6",
    "Åž": "\u015e",
    "Ãœ": "\u00dc",
    "â€™": "'",
    "â€˜": "'",
    "â€œ": '"',
    "â€": '"',
    "â€“": "-",
    "â€”": "-",
}

TURKISH_TRANSLATION = str.maketrans(
    {
        "\u00e7": "c",
        "\u011f": "g",
        "\u0131": "i",
        "\u00f6": "o",
        "\u015f": "s",
        "\u00fc": "u",
        "\u00c7": "c",
        "\u011e": "g",
        "\u0130": "i",
        "\u00d6": "o",
        "\u015e": "s",
        "\u00dc": "u",
    }
)

TURKISH_CHAR_CLASS = "a-zA-Z0-9\u00e7\u011f\u0131\u00f6\u015f\u00fc\u00c7\u011e\u0130\u00d6\u015e\u00dc@.+#_-"

SPACED_TOKEN_RE = re.compile(rf"^[{TURKISH_CHAR_CLASS}]$")
INLINE_SPACED_WORD_RE = re.compile(
    rf"(?<!\S)(?:[{TURKISH_CHAR_CLASS}]\s+){{2,}}[{TURKISH_CHAR_CLASS}](?!\S)"
)

SEMANTIC_ALIASES: List[Tuple[str, str]] = [
    (r"\bnode\s*js\b", "node.js"),
    (r"\bnext\s*js\b", "next.js"),
    (r"\breact\s+native\b", "reactnative"),
    (r"\bc\s*#\b", "c#"),
    (r"\bc\s*\+\s*\+\b", "c++"),
    (r"\bfull[\s-]*stack\b", "fullstack"),
    (r"\brest[\s-]*api\b", "rest api"),
    (r"\baccount\s+management\b|\bmüşteri ilişkileri\b|\bcustomer relationship management\b", "account_management"),
    (r"\bpenetration testing\b|\bpentest\b|\bsızma testi\b", "pentest"),
    (r"\bethical hacking\b|\betik hacking\b", "pentest"),
    (r"\bthreat hunting\b|\btehdit avcılığı\b", "threat_hunting"),
    (r"\bincident response\b|\bolay müdahale\b", "incident_response"),
    (r"\bsecurity operations center\b|\bsoc\b", "soc"),
    (r"\bactive directory\b", "active_directory"),
    (r"\bmachine learning\b|\bmakine öğrenmesi\b", "machine_learning"),
    (r"\bnatural language processing\b|\bdoğal dil işleme\b", "nlp"),
    (r"\bcomputer vision\b|\bgörüntü işleme\b", "computer_vision"),
    (r"\bhuman resources\b|\binsan kaynakları\b|\bik\b", "human_resources"),
    (r"\buser experience\b|\bkullanıcı deneyimi\b", "user_experience"),
    (r"\bdata science\b|\bveri bilimi\b", "data_science"),
    (r"\bzero trust\b|\bsıfır güven\b", "zero_trust"),
]


def repair_common_mojibake(text: str) -> str:
    if not isinstance(text, str):
        return ""

    repaired = text
    for broken, fixed in MOJIBAKE_REPLACEMENTS.items():
        repaired = repaired.replace(broken, fixed)
    return repaired


def fold_text_for_matching(text: str) -> str:
    return repair_common_mojibake(text).lower().translate(TURKISH_TRANSLATION)


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""

    text = repair_common_mojibake(text)
    text = text.replace("\r", "\n")
    text = fix_spaced_text(text)
    text = text.lower()
    text = apply_semantic_aliases(text)

    text = re.sub(r"[^a-z0-9çğıöşü\s@.+#_]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def apply_semantic_aliases(text: str) -> str:
    normalized = repair_common_mojibake(text.lower())
    for pattern, replacement in SEMANTIC_ALIASES:
        normalized = re.sub(pattern, replacement, normalized)
    return normalized


def fix_spaced_text(text: str) -> str:
    def join_inline_spaced_words(value: str) -> str:
        return INLINE_SPACED_WORD_RE.sub(lambda match: "".join(match.group(0).split()), value)

    normalized_lines = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        parts = re.split(r"(\s{2,})", line)
        rebuilt_parts = []

        for part in parts:
            if not part:
                continue

            if re.fullmatch(r"\s{2,}", part):
                rebuilt_parts.append(" ")
                continue

            tokens = part.split()
            spaced_token_count = sum(1 for token in tokens if SPACED_TOKEN_RE.fullmatch(token))
            single_char_ratio = spaced_token_count / len(tokens) if tokens else 0.0

            if len(tokens) >= 3 and single_char_ratio >= 0.8:
                rebuilt_parts.append("".join(tokens))
            else:
                rebuilt_parts.append(join_inline_spaced_words(part))

        normalized_lines.append("".join(rebuilt_parts))

    text = " ".join(normalized_lines)
    text = re.sub(r"\s+", " ", text)
    return text
