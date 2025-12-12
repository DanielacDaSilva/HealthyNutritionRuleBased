# -----------------------------------------------------------
# SCORING ENGINE — ADD-ON MODULE FOR HEALTH MISINFORMATION IA
# -----------------------------------------------------------

def score_document(
    red_hits,
    unsafe_hits,
    false_hits,
    science_hits,
    text_length
):
    """
    Generates a final reliability score (0–100)
    based on detected misinformation patterns.
    """

    score = 100

    # Penalidades
    score -= len(red_hits) * 8            # red flags muito fortes
    score -= len(unsafe_hits) * 10        # dietas perigosas
    score -= len(false_hits) * 15         # alegações falsas

    # Recompensa por linguagem científica
    score += len(science_hits) * 5

    # Penalidade por texto muito curto (falta de contexto)
    if text_length < 300:
        score -= 10

    # Limites
    if score < 0:
        score = 0

    if score > 100:
        score = 100

    return score


def classify_score(score):
    """
    Converts a numeric score into a classification label.
    """

    if score >= 80:
        return "SCIENTIFIC / RELIABLE"

    if score >= 50:
        return "PARTIALLY RELIABLE"

    if score >= 30:
        return "UNRELIABLE / QUESTIONABLE"

    return "MISINFORMATION / UNSAFE"
