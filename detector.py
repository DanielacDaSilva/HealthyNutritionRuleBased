import re
import json

# Importa as regras avançadas (VOCÊ já criou advanced_rules.py)
from advanced_rules import (
    EXTRA_RED_FLAGS,
    EXTRA_UNSAFE_DIETS,
    EXTRA_FALSE_CLAIMS,
    EXTRA_TOPICS,
    EXTRA_SCIENCE_MARKERS
)

# Importa o módulo de pontuação (VOCÊ já criou scoring_engine.py)
from scoring_engine import score_document, classify_score


# -------------------------------------------------------------------
# LOAD HEALTH DATABASE
# -------------------------------------------------------------------
def load_health_db():
    with open("health_data.json", "r", encoding="utf-8") as f:
        return json.load(f)

HEALTH_DB = load_health_db()


# -------------------------------------------------------------------
# BASE RULES — ORIGINAL + EXTENDED
# -------------------------------------------------------------------

# RED FLAGS → suas regras + regras avançadas
RED_FLAG_PATTERNS = [
    r"lose\s+\d+\s*(lbs|pounds|kg|kgs)\s+in\s+\d+\s*(day|days|week|weeks)",
    r"drop\s+\d+\s*(lbs|pounds)",
    r"lose weight fast",
    r"rapid fat loss",
    r"overnight weight loss",
    r"miracle",
    r"zero effort",
    r"extreme diet",
    r"burn fat fast",
    r"cut all carbs",
    r"no carbs",
    r"cut all sugar"
]

RED_FLAG_PATTERNS += EXTRA_RED_FLAGS


# UNSAFE DIETS → suas regras + regras avançadas
UNSAFE_DIETS = [
    "zero carb",
    "no carb",
    "no sugar",
    "no fiber",
    "no fat",
    "liquid only",
    "detox only",
    "juice only"
]

UNSAFE_DIETS += EXTRA_UNSAFE_DIETS


# FALSE CLAIMS → suas regras + regras avançadas
FALSE_CLAIMS = [
    "lose more than 3 pounds of fat per day",
    "eat anything and lose weight",
    "no calories needed",
    "carbs always make you fat",
    "sugar always causes obesity"
]

FALSE_CLAIMS += EXTRA_FALSE_CLAIMS


# MARCADORES CIENTÍFICOS → seus + avançados
SCIENTIFIC_MARKERS = [
    "PMID",
    "DOI",
    "clinical trial",
    "randomized",
    "placebo",
    "PubMed"
]

SCIENTIFIC_MARKERS += EXTRA_SCIENCE_MARKERS


# TÓPICOS → dados do health_db + advanced_rules
TOPIC_MAP = HEALTH_DB.get("nutrition_topics", {})
TOPIC_MAP.update(EXTRA_TOPICS)


# -------------------------------------------------------------------
# TEXT ANALYZER
# -------------------------------------------------------------------
def analyze_text(article_text, expert_links, doctors_db, health_db):

    text = article_text.lower()
    reasons = []
    invalid_experts = []
    valid_experts = []

    # -----------------------------------------
    # VALIDAR ESPECIALISTAS
    # -----------------------------------------
    for link in expert_links:
        if any(doc["serial"] in link for doc in doctors_db):
            valid_experts.append(link)
        else:
            invalid_experts.append(link)

    # -----------------------------------------
    # RED FLAGS
    # -----------------------------------------
    red_hits = []
    for rule in RED_FLAG_PATTERNS:
        if re.search(rule, text, re.IGNORECASE):
            red_hits.append(rule)

    # -----------------------------------------
    # UNSAFE DIETS
    # -----------------------------------------
    unsafe_hits = []
    for diet in UNSAFE_DIETS:
        if diet.lower() in text:
            unsafe_hits.append(diet)

    # -----------------------------------------
    # FALSE CLAIMS
    # -----------------------------------------
    false_hits = []
    for claim in FALSE_CLAIMS:
        if claim.lower() in text:
            false_hits.append(claim)

    # -----------------------------------------
    # SCIENTIFIC MARKERS
    # -----------------------------------------
    science_hits = []
    for sci in SCIENTIFIC_MARKERS:
        if sci.lower() in text:
            science_hits.append(sci)

    # -----------------------------------------
    # CLASSIFICATION
    # -----------------------------------------
    if false_hits or red_hits or unsafe_hits:
        verdict = "INCORRECT"
    elif science_hits:
        verdict = "SCIENTIFIC"
    else:
        verdict = "NEEDS_REVIEW"

    # -----------------------------------------
    # BUILD REASONS
    # -----------------------------------------
    if red_hits:
        reasons.append("Contains strong red-flag language or extreme weight-loss claims.")

    if unsafe_hits:
        reasons.append("Promotes unsafe or extreme dietary patterns.")

    if false_hits:
        reasons.append("Includes scientifically impossible or false health claims.")

    if not reasons:
        reasons.append("No immediate misinformation patterns detected, but expert review is recommended.")

    # -----------------------------------------
    # SCORING ENGINE — AQUI ESTÁ A IA DE PONTUAÇÃO
    # -----------------------------------------
    score = score_document(
        red_hits,
        unsafe_hits,
        false_hits,
        science_hits,
        len(article_text)
    )

    score_label = classify_score(score)

    # -----------------------------------------
    # OUTPUT FINAL
    # -----------------------------------------
    return {
        "verdict": verdict,
        "reasons": reasons,
        "valid_experts": valid_experts,
        "invalid_experts": invalid_experts,
        "detected_lbs_per_week": False,
        "score": score,
        "score_label": score_label
    }
