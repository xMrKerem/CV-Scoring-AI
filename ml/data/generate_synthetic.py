import json
import os
import random
import sys

from faker import Faker
from colorama import Fore, Style, init
from tqdm import tqdm

init(autoreset=True)

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.utils.text_cleaning import repair_common_mojibake

fake = Faker("tr_TR")

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
UNIVERSITY_JSON_PATH = os.path.join(BASE_DIR, "turkiye-universiteleri-ve-bolumleri.json")
OUTPUT_PATH = os.path.join(BASE_DIR, "ml", "data", "synthetic_reports.json")

DOMAINS = {
    "software": {
        "titles": [
            "Full Stack Developer",
            "Backend Developer",
            "Frontend Developer",
            "Software Developer",
            "Web Developer",
        ],
        "skills": [
            "Node.js", "Express", "MongoDB", "PostgreSQL", "Svelte", "React",
            "TypeScript", "JavaScript", "REST API", "Docker", "Git", "Redis",
            "JWT", "Microservice", "Next.js", "Python", "FastAPI",
        ],
        "projects": [
            "staj takip sistemi geliştirdim",
            "rol tabanlı kullanıcı yönetimi modülü geliştirdim",
            "REST API entegrasyonları yaptım",
            "frontend-backend haberleşmesini kurdum",
            "MongoDB veri modeli tasarladım",
            "servis katmanında hata yönetimi geliştirdim",
            "kimlik doğrulama ve yetkilendirme akışını kurguladım",
            "kurumsal dashboard ekranları geliştirdim",
        ],
        "internships": [
            "bir yazılım ekibinde backend stajyeri olarak görev aldım",
            "full-stack geliştirme süreçlerinde aktif rol üstlendim",
            "kurumsal web uygulamalarının bakım ve geliştirmesinde yer aldım",
            "web tabanlı ürün geliştirme süreçlerinde çalıştım",
        ],
    },
    "cybersecurity": {
        "titles": [
            "Cyber Security Enthusiast",
            "SOC Analyst Intern",
            "Blue Team Intern",
            "Security Analyst Candidate",
        ],
        "skills": [
            "SIEM", "Wireshark", "Nmap", "Kali Linux", "SOC", "Firewall",
            "IDS/IPS", "Pentest", "Log Analysis", "Threat Hunting",
            "Burp Suite", "Metasploit", "OWASP", "Network Security",
        ],
        "projects": [
            "güvenlik loglarını analiz ettim",
            "sızma testi çıktıları üzerinde çalıştım",
            "ağ trafiğini inceleyerek anomali tespiti yaptım",
            "güvenlik olaylarını sınıflandırdım",
            "zafiyet tarama sonuçlarını raporladım",
            "web uygulamalarında güvenlik testleri gerçekleştirdim",
            "güvenlik alarm korelasyonu üzerine çalıştım",
        ],
        "internships": [
            "siber güvenlik ekibinde staj yaptım",
            "SOC ortamında alarm ve log analizi süreçlerinde görev aldım",
            "ağ güvenliği ve güvenlik izleme faaliyetlerinde yer aldım",
            "zafiyet yönetimi ve güvenlik raporlama süreçlerinde çalıştım",
        ],
    },
    "ai": {
        "titles": [
            "AI Developer",
            "Machine Learning Intern",
            "Data Science Candidate",
            "Computer Vision Enthusiast",
        ],
        "skills": [
            "Python", "scikit-learn", "TensorFlow", "PyTorch", "OpenCV",
            "Pandas", "NumPy", "NLP", "Computer Vision", "Feature Engineering",
            "Model Evaluation", "TF-IDF", "FastAPI", "Jupyter",
        ],
        "projects": [
            "metin sınıflandırma modeli geliştirdim",
            "görüntü işleme tabanlı bir prototip üzerinde çalıştım",
            "veri temizleme ve özellik çıkarımı adımlarını uyguladım",
            "makine öğrenmesi modellerinin performansını değerlendirdim",
            "sentetik veri üretimi üzerine deneyler yaptım",
            "doğal dil işleme tabanlı analiz akışı geliştirdim",
            "eğitim verisi kalitesini artırmaya yönelik çalışmalar yaptım",
        ],
        "internships": [
            "yapay zeka ekibinde stajyer mühendis olarak görev aldım",
            "veri bilimi ve makine öğrenmesi süreçlerinde aktif rol üstlendim",
            "model geliştirme ve değerlendirme çalışmalarına katkı sağladım",
            "görüntü işleme ve analiz projelerinde yer aldım",
        ],
    },
    "embedded": {
        "titles": [
            "Embedded Systems Developer",
            "Embedded Software Intern",
            "Electronics Candidate",
            "Firmware Developer Candidate",
        ],
        "skills": [
            "C", "C++", "STM32", "RTOS", "UART", "SPI", "I2C", "CAN",
            "ARM", "Embedded Linux", "FPGA", "VHDL", "Verilog", "PCB",
        ],
        "projects": [
            "stm32 tabanlı gömülü yazılım geliştirdim",
            "uart ve spi haberleşme testleri yaptım",
            "gerçek zamanlı görev akışlarını inceledim",
            "sensör verisi okuma ve işleme modülü geliştirdim",
            "donanım-yazılım entegrasyon süreçlerinde görev aldım",
            "mikrodenetleyici tabanlı prototip geliştirdim",
            "seri haberleşme ve sürücü katmanında geliştirmeler yaptım",
        ],
        "internships": [
            "gömülü sistemler ekibinde staj yaptım",
            "donanım doğrulama ve gömülü yazılım geliştirme süreçlerinde yer aldım",
            "mikrodenetleyici tabanlı projelerde aktif çalıştım",
            "elektronik ve firmware ekipleriyle ortak çalıştım",
        ],
    },
}

DOMAIN_DEPARTMENT_KEYWORDS = {
    "software": [
        "bilgisayar mühendisliği", "yazılım mühendisliği",
        "bilişim sistemleri mühendisliği", "bilgisayar programcılığı",
        "bilgisayar teknolojisi", "yönetim bilişim sistemleri",
        "bilgi güvenliği teknolojisi", "matematik ve bilgisayar bilimleri",
        "istatistik ve bilgisayar bilimleri",
    ],
    "cybersecurity": [
        "bilgisayar mühendisliği", "yazılım mühendisliği",
        "bilgi güvenliği teknolojisi", "bilgisayar programcılığı",
        "bilişim sistemleri mühendisliği", "elektrik-elektronik mühendisliği",
        "elektronik haberleşme", "internet ve ağ teknolojileri", "siber güvenlik",
    ],
    "ai": [
        "bilgisayar mühendisliği", "yazılım mühendisliği",
        "yapay zeka ve veri mühendisliği", "matematik ve bilgisayar bilimleri",
        "istatistik ve bilgisayar bilimleri", "bilişim sistemleri mühendisliği",
        "bilgisayar programcılığı",
    ],
    "embedded": [
        "elektrik-elektronik mühendisliği", "mekatronik mühendisliği",
        "makine mühendisliği", "uçak mühendisliği",
        "uçak ve uzay mühendisliği", "elektronik teknolojisi",
        "elektronik haberleşme", "mekatronik", "bilgisayar mühendisliği",
    ],
}

SOFT_SKILLS = [
    "takım çalışmasına yatkınım",
    "öğrenmeye açığım",
    "analitik düşünme yeteneğine sahibim",
    "iletişim becerilerim güçlüdür",
    "sorumluluk sahibiyim",
    "problem çözme becerim kuvvetlidir",
]

LANGUAGES = ["İngilizce", "Almanca"]
CERTIFICATES = [
    "BTK Akademi Siber Güvenlik Eğitimi",
    "Python ile Makine Öğrenmesi Sertifikası",
    "Docker ve Konteyner Teknolojileri Eğitimi",
    "CCNA Giriş Seviyesi Eğitimi",
    "Temel Linux Eğitimi",
    "Web Uygulama Güvenliği Eğitimi",
]

DOMAIN_TRAININGS = {
    "software": [
        "REST API geliştirme üzerine proje tabanlı eğitimler tamamladım",
        "Git, Docker ve backend mimarileri konusunda uygulamalı çalışmalar yaptım",
        "Node.js ve TypeScript ile web servis geliştirme denemeleri yaptım",
    ],
    "cybersecurity": [
        "BTK Akademi ve benzeri platformlarda siber güvenlik eğitimleri tamamladım",
        "Wireshark, Nmap ve temel log analizi üzerine lab çalışmaları yaptım",
        "web güvenliği, zafiyet tarama ve ağ gözlemi üzerine uygulamalar yaptım",
    ],
    "ai": [
        "veri temizleme, modelleme ve temel makine öğrenmesi akışları üzerine çalıştım",
        "Python, Pandas ve scikit-learn ile uygulamalı notebook çalışmaları yaptım",
        "görüntü işleme ve NLP odaklı mini projeler geliştirdim",
    ],
    "embedded": [
        "STM32 ve temel haberleşme protokolleri üzerine uygulamalı çalışmalar yaptım",
        "gömülü C, UART ve sensör haberleşmesi üzerine mini projeler geliştirdim",
        "mikrodenetleyici tabanlı sistemlerde test ve entegrasyon denemeleri yaptım",
    ],
}

DOMAIN_FOUNDATION_PROJECTS = {
    "software": [
        "CRUD tabanlı web uygulaması geliştirdim",
        "JWT ile kimlik doğrulama akışı oluşturdum",
        "veritabanı bağlantısı olan backend servisleri geliştirdim",
    ],
    "cybersecurity": [
        "Nmap ile temel ağ keşfi ve servis tarama çalışmaları yaptım",
        "Wireshark ile paket inceleme ve trafik analizi denemeleri yaptım",
        "OWASP temelli web güvenliği notları ve testleri üzerinde çalıştım",
    ],
    "ai": [
        "sınıflandırma problemi için temel model denemeleri yaptım",
        "veri ön işleme ve öznitelik çıkarımı adımları uyguladım",
        "basit tahmin modelleri geliştirip sonuçları karşılaştırdım",
    ],
    "embedded": [
        "STM32 ile temel GPIO ve sensör okuma uygulamaları geliştirdim",
        "UART/SPI haberleşmesi üzerine mini testler yaptım",
        "mikrodenetleyici tabanlı prototiplerde hata ayıklama çalışmaları yaptım",
    ],
}

ACHIEVEMENT_SNIPPETS = {
    "software": [
        "API uç noktalarını test ederek hata senaryolarını azalttım",
        "modüler kod yapısı kurarak geliştirme sürecini düzenledim",
        "veri modeli tasarımını iyileştirerek geliştirilebilirliği artırdım",
    ],
    "cybersecurity": [
        "tespit ettiğim güvenlik bulgularını düzenli şekilde raporladım",
        "lab ortamında farklı güvenlik senaryolarını tekrar ederek pratik yaptım",
        "temel zafiyetleri sınıflandırarak önceliklendirme mantığı geliştirdim",
    ],
    "ai": [
        "farklı modellerin sonuçlarını karşılaştırarak en uygun yaklaşımı belirledim",
        "veri kalitesini iyileştirmek için ön işleme adımları oluşturdum",
        "sonuçları görselleştirerek yorumlanabilirliği artırdım",
    ],
    "embedded": [
        "test sürecinde haberleşme hatalarını tespit edip düzelttim",
        "donanım ve yazılım entegrasyonunda temel sorunları giderdim",
        "kaynak kullanımını gözlemleyerek sistem davranışını analiz ettim",
    ],
}

NEGATIVE_EXAM_SNIPPETS = [
    "Aşağıdakilerden hangisi türevin geometrik yorumunu ifade eder? A) Eğri altındaki alan B) Teğetin eğimi C) Limit değeri D) İntegral sabiti",
    "Bir torbada 5 kırmızı ve 3 mavi top vardır. Rastgele seçilen iki topun aynı renk olma olasılığı nedir?",
    "Mantık sorusu: Tüm A'lar B ise ve bazı B'ler C ise aşağıdakilerden hangisi kesin doğrudur?",
    "Bir sayının yüzde 20 eksiğinin 48 olduğu bilinmektedir. Buna göre sayı kaçtır?",
]

NEGATIVE_LECTURE_NOTES = [
    "İşletim sistemleri dersinde süreç zamanlayıcıları, bellek yönetimi ve dosya sistemleri detaylı biçimde incelenmiştir.",
    "Diferansiyel denklemler konusunda lineer sistemlerin çözümü, başlangıç değer problemleri ve Laplace dönüşümü ele alınmıştır.",
    "Veri yapıları ders notunda bağlı liste, yığın, kuyruk ve ağaç yapılarının teorik özellikleri açıklanmıştır.",
    "Sayısal mantık dersinde kombinasyonel devreler ve flip-flop yapıları üzerinde durulmuştur.",
]

NEGATIVE_TECHNICAL_TEXTS = [
    "Bu dokümanda API gateway mimarisi, servis keşfi, rate limit ve yük dengeleme stratejileri anlatılmaktadır.",
    "Makine öğrenmesinde overfitting problemi, regularization yaklaşımları ve model genelleme performansı üzerine değerlendirme yapılmıştır.",
    "Ağ güvenliğinde IDS ve IPS sistemlerinin konumlandırılması, olay korelasyonu ve alarm yönetimi süreçleri açıklanmıştır.",
    "Gömülü sistemlerde zamanlama, bellek kısıtları ve kesme tabanlı mimari yaklaşımlar değerlendirilmektedir.",
]

NEGATIVE_FORMAL_TEXTS = [
    "İlgili evraklar tarafımızca incelenmiş olup gerekli değerlendirmeler tamamlandıktan sonra geri dönüş sağlanacaktır.",
    "Toplantı kapsamında gündem maddeleri değerlendirilmiş, alınan kararların ilgili birimlere iletilmesine karar verilmiştir.",
    "Resmi yazışma kurallarına uygun olarak düzenlenen belge, imza süreci sonrasında arşive kaldırılmıştır.",
    "Talebiniz ilgili birim tarafından değerlendirilmiş olup uygun görülmesi halinde tarafınıza bilgi verilecektir.",
]

NEGATIVE_JOB_POSTS = [
    "Şirketimiz bünyesinde görev alacak yazılım geliştirme uzmanı aranmaktadır. Adayların ekip çalışmasına yatkın olması beklenmektedir.",
    "Açık pozisyon için ağ güvenliği alanında temel bilgiye sahip, raporlama becerileri kuvvetli adaylar değerlendirilecektir.",
    "Aranan nitelikler: Python bilgisi, problem çözme becerisi, takım çalışmasına uyum, iyi derecede İngilizce.",
    "Pozisyon kapsamında adayın kurumsal yazılım projelerinde görev alması beklenmektedir.",
]

LAYOUT_STYLES = [
    "clean_cv",
    "bullet_cv",
    "two_column_extracted",
    "compressed_cv",
    "messy_pdf_extract",
]


def normalize_text(text: str) -> str:
    return (
        text.lower()
        .replace("i̇", "i")
        .replace("â€“", "-")
        .replace("â€”", "-")
        .strip()
    )


def maybe(prob: float) -> bool:
    return random.random() < prob


def choose_quality() -> str:
    return random.choices(["high", "medium", "low"], weights=[0.28, 0.47, 0.25], k=1)[0]


def quality_score_range(quality: str) -> tuple[int, int]:
    if quality == "high":
        return (80, 95)
    if quality == "medium":
        return (58, 79)
    return (30, 57)


def load_university_department_pool(json_path: str = UNIVERSITY_JSON_PATH) -> list[dict]:
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"University dataset not found: {json_path}")

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    pool = []
    for _, university_data in data.items():
        university_name = university_data.get("name", "").strip()
        faculties = university_data.get("faculties", {})
        if not university_name or not faculties:
            continue

        for _, faculty_data in faculties.items():
            faculty_name = faculty_data.get("name", "").strip()
            departments = faculty_data.get("departments", [])
            for department in departments:
                department_name = str(department).strip()
                if not department_name:
                    continue

                pool.append(
                    {
                        "university": university_name,
                        "faculty": faculty_name,
                        "department": department_name,
                    }
                )
    return pool


def department_matches_domain(department: str, domain: str) -> bool:
    normalized = normalize_text(department)
    return any(keyword in normalized for keyword in DOMAIN_DEPARTMENT_KEYWORDS.get(domain, []))


def split_department_pool_by_domain(pool: list[dict], domain: str) -> tuple[list[dict], list[dict]]:
    matched = []
    unmatched = []
    for item in pool:
        if department_matches_domain(item["department"], domain):
            matched.append(item)
        else:
            unmatched.append(item)
    return matched, unmatched


def choose_education_for_domain(pool: list[dict], domain: str, quality: str) -> dict:
    matched, unmatched = split_department_pool_by_domain(pool, domain)

    if quality == "high":
        source = matched or pool
    elif quality == "medium":
        source = matched if matched and maybe(0.85) else pool
    else:
        source = matched if matched and maybe(0.75) else (unmatched or pool)

    return random.choice(source)


def build_contact_block() -> str:
    return f"{fake.name()} | {fake.email()} | {fake.phone_number()} | {fake.city()}"


def build_title_block(domain: str) -> str:
    return random.choice(DOMAINS[domain]["titles"])


def build_link_block() -> str:
    username = fake.user_name()
    return f"Bağlantılar: github.com/{username} | linkedin.com/in/{username}"


def build_profile_summary(domain: str, quality: str) -> str:
    skill = random.choice(DOMAINS[domain]["skills"])
    internship = random.choice(DOMAINS[domain]["internships"])
    training = random.choice(DOMAIN_TRAININGS[domain])

    if quality == "high":
        return (
            f"{skill} ve ilgili teknolojiler üzerinde deneyim kazanmış, "
            f"staj ve proje tecrübesi bulunan bir mühendislik öğrencisiyim. "
            f"{internship}."
        )
    if quality == "medium":
        return (
            f"{skill} başta olmak üzere teknik alanlarda gelişmek isteyen bir öğrenciyim. "
            f"{internship}."
        )
    return (
        f"{skill} ve ilgili temel alanlarda kendimi geliştiren bir öğrenciyim. "
        f"{training}."
    )


def build_education_block(education_item: dict, quality: str) -> str:
    if quality == "high":
        grade = round(random.uniform(3.00, 3.90), 2)
    elif quality == "medium":
        grade = round(random.uniform(2.40, 3.40), 2)
    else:
        grade = round(random.uniform(1.90, 3.00), 2)

    gno_text = random.choice(["GNO", "AGNO", "Genel Not Ortalaması", "Not Ortalaması", "GPA"])

    return (
        f"Eğitim: {education_item['university']} - {education_item['faculty']} - "
        f"{education_item['department']} | {gno_text}: {grade}"
    )


def build_skills_block(domain: str, quality: str) -> str:
    skills = DOMAINS[domain]["skills"]

    if quality == "high":
        count = random.randint(6, 9)
    elif quality == "medium":
        count = random.randint(4, 6)
    else:
        count = random.randint(3, 5)

    selected = random.sample(skills, k=min(len(skills), count))
    if quality == "low" and maybe(0.45):
        selected += random.sample(SOFT_SKILLS, k=2)

    return "Teknik Yetenekler: " + ", ".join(selected)


def build_project_block(domain: str, quality: str) -> str:
    projects = DOMAINS[domain]["projects"]

    if quality == "high":
        chosen = random.sample(projects, k=3)
    elif quality == "medium":
        chosen = random.sample(projects, k=2)
    else:
        chosen = [
            random.choice(DOMAIN_FOUNDATION_PROJECTS[domain]),
            random.choice(
                [
                    "çeşitli projelerde görev aldım",
                    "temel düzeyde geliştirme yaptım",
                    "ekip çalışmalarına destek verdim",
                    "uygulama geliştirme süreçlerini gözlemledim",
                ]
            ),
        ]

    return "Projeler: " + " | ".join(chosen)


def build_experience_block(domain: str, quality: str) -> str:
    internship = random.choice(DOMAINS[domain]["internships"])
    project = random.choice(DOMAINS[domain]["projects"])
    achievement = random.choice(ACHIEVEMENT_SNIPPETS[domain])

    if quality == "high":
        return f"Deneyim: {internship}. Bu süreçte {project} ve {achievement}."
    if quality == "medium":
        return f"Deneyim: {internship}. Bu staj boyunca {project} ve {achievement}."
    return f"Deneyim: staj, atölye veya uygulamalı çalışmalarda {project}. Bu süreçte {achievement}."


def build_language_block() -> str:
    return f"Yabancı Dil: {random.choice(LANGUAGES)} ({random.choice(['B1', 'B2', 'C1'])})"


def build_certificate_block(domain: str, quality: str) -> str:
    if quality == "low" and not maybe(0.55):
        return ""

    base_count = 2 if quality == "high" and maybe(0.6) else 1
    selected = random.sample(CERTIFICATES, k=min(len(CERTIFICATES), base_count))

    if quality in {"medium", "low"} and maybe(0.6):
        selected.append(random.choice(DOMAIN_TRAININGS[domain]))

    return "Sertifikalar: " + ", ".join(dict.fromkeys(selected))


def build_reference_block(quality: str) -> str:
    if quality == "low" and not maybe(0.20):
        return ""

    position = random.choice(
        [
            "Yazılım Takım Lideri",
            "Siber Güvenlik Uzmanı",
            "Ar-Ge Mühendisi",
            "Proje Yöneticisi",
            "Akademik Danışman",
        ]
    )
    return f"Referans: {fake.name()} - {position}"


def build_achievement_block(domain: str, quality: str) -> str:
    if quality == "low" and not maybe(0.55):
        return ""

    snippets = random.sample(ACHIEVEMENT_SNIPPETS[domain], k=2 if quality == "high" else 1)
    return "Öne Çıkanlar: " + " | ".join(snippets)


def apply_layout_style(blocks: list[str], style: str) -> str:
    if style == "clean_cv":
        return "\n".join(blocks)
    if style == "bullet_cv":
        return "\n".join(f"- {block}" for block in blocks)
    if style == "compressed_cv":
        return " || ".join(blocks)
    if style == "two_column_extracted":
        left = blocks[::2]
        right = blocks[1::2]
        merged = []
        max_len = max(len(left), len(right))
        for index in range(max_len):
            left_part = left[index] if index < len(left) else ""
            right_part = right[index] if index < len(right) else ""
            merged.append(f"{left_part} {right_part}".strip())
        return "\n".join(merged)
    if style == "messy_pdf_extract":
        joined = "\n".join(blocks)
        joined = joined.replace(" | ", " ")
        joined = joined.replace("Projeler:", "Projeler ")
        joined = joined.replace("Deneyim:", "Deneyim ")
        joined = joined.replace("Teknik Yetenekler:", "Yetenekler ")
        joined = joined.replace("Eğitim:", "Egitim ")
        joined = joined.replace("\n", " ")
        return " ".join(joined.split())
    return "\n".join(blocks)


def build_positive_cv(domain: str, quality: str, university_pool: list[dict]) -> dict:
    low_score, high_score = quality_score_range(quality)
    score = random.randint(low_score, high_score)
    layout_style = random.choice(LAYOUT_STYLES)
    education_item = choose_education_for_domain(university_pool, domain, quality)

    blocks = [
        build_contact_block(),
        build_title_block(domain),
        build_profile_summary(domain, quality),
        build_link_block(),
        build_education_block(education_item, quality),
        build_skills_block(domain, quality),
        build_project_block(domain, quality),
        build_experience_block(domain, quality),
        build_language_block(),
    ]

    certificate_block = build_certificate_block(domain, quality)
    if certificate_block:
        blocks.append(certificate_block)

    achievement_block = build_achievement_block(domain, quality)
    if achievement_block:
        blocks.append(achievement_block)

    reference_block = build_reference_block(quality)
    if reference_block:
        blocks.append(reference_block)

    if quality == "low":
        if maybe(0.50):
            blocks.append("Kişisel Özellikler: " + ", ".join(random.sample(SOFT_SKILLS, k=3)))
        if maybe(0.20):
            keep_count = random.randint(6, max(6, len(blocks) - 1))
            blocks = blocks[:keep_count]

    if quality == "medium" and maybe(0.35):
        blocks.append("Kişisel Özellikler: " + ", ".join(random.sample(SOFT_SKILLS, k=2)))

    text = apply_layout_style(blocks, layout_style)
    return {
        "text": text,
        "is_cv": True,
        "domain": domain,
        "score": score,
        "quality": quality,
        "source": "synthetic_positive",
        "layout_style": layout_style,
    }


def build_negative_exam() -> dict:
    return {
        "text": "\n".join(random.sample(NEGATIVE_EXAM_SNIPPETS, k=2)),
        "is_cv": False,
        "domain": "none",
        "score": random.randint(0, 10),
        "quality": "invalid",
        "source": "synthetic_negative_exam",
        "layout_style": "plain_text",
    }


def build_negative_notes() -> dict:
    return {
        "text": "\n".join(random.sample(NEGATIVE_LECTURE_NOTES, k=2)),
        "is_cv": False,
        "domain": "none",
        "score": random.randint(5, 18),
        "quality": "invalid",
        "source": "synthetic_negative_notes",
        "layout_style": "plain_text",
    }


def build_negative_technical_text() -> dict:
    return {
        "text": "\n".join(random.sample(NEGATIVE_TECHNICAL_TEXTS, k=2)),
        "is_cv": False,
        "domain": "none",
        "score": random.randint(6, 22),
        "quality": "invalid",
        "source": "synthetic_negative_technical",
        "layout_style": "plain_text",
    }


def build_negative_formal_text() -> dict:
    return {
        "text": "\n".join(random.sample(NEGATIVE_FORMAL_TEXTS, k=2)),
        "is_cv": False,
        "domain": "none",
        "score": random.randint(0, 12),
        "quality": "invalid",
        "source": "synthetic_negative_formal",
        "layout_style": "plain_text",
    }


def build_negative_job_post() -> dict:
    return {
        "text": "\n".join(random.sample(NEGATIVE_JOB_POSTS, k=2)),
        "is_cv": False,
        "domain": "none",
        "score": random.randint(5, 16),
        "quality": "invalid",
        "source": "synthetic_negative_job_post",
        "layout_style": "plain_text",
    }


def build_negative_sample() -> dict:
    return random.choice(
        [
            build_negative_exam,
            build_negative_notes,
            build_negative_technical_text,
            build_negative_formal_text,
            build_negative_job_post,
        ]
    )()


def generate_dataset(total_samples: int = 3500, negative_ratio: float = 0.30) -> list[dict]:
    dataset = []
    domains = list(DOMAINS.keys())
    university_pool = load_university_department_pool()

    negative_count = int(total_samples * negative_ratio)
    positive_count = total_samples - negative_count

    print(f"{Fore.CYAN}[synthetic] [1/4] %25 - Pozitif örnekler üretiliyor...{Style.RESET_ALL}")
    for _ in tqdm(range(positive_count), desc="positive_samples", colour="green"):
        domain = random.choice(domains)
        quality = choose_quality()
        sample = build_positive_cv(domain, quality, university_pool)
        sample["text"] = repair_common_mojibake(sample["text"])
        dataset.append(sample)

    print(f"{Fore.CYAN}[synthetic] [2/4] %50 - Negatif örnekler üretiliyor...{Style.RESET_ALL}")
    for _ in tqdm(range(negative_count), desc="negative_samples", colour="yellow"):
        sample = build_negative_sample()
        sample["text"] = repair_common_mojibake(sample["text"])
        dataset.append(sample)

    print(f"{Fore.CYAN}[synthetic] [3/4] %75 - Veri karıştırılıyor...{Style.RESET_ALL}")
    random.shuffle(dataset)
    return dataset


if __name__ == "__main__":
    print(f"{Fore.CYAN}[synthetic] [0/4] %0 - Sentetik veri üretimi başlıyor...{Style.RESET_ALL}")
    data = generate_dataset(total_samples=3500, negative_ratio=0.30)

    print(f"{Fore.CYAN}[synthetic] [4/4] %100 - JSON dosyası yazılıyor...{Style.RESET_ALL}")
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print(f"{Fore.GREEN}{len(data)} örnek üretildi -> {OUTPUT_PATH}{Style.RESET_ALL}")
