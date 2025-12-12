# -----------------------------------------------------------
# ADVANCED NUTRITION MISINFORMATION RULES (ADD-ON MODULE)
# -----------------------------------------------------------
# This file DOES NOT replace anything in detector.py.
# It only ADDS new extended vocabulary and rules.
# -----------------------------------------------------------

EXTRA_RED_FLAGS = [
    "shred fat fast",
    "melt fat rapidly",
    "lose weight with no effort",
    "instant weight loss",
    "extreme fat shredding",
    "drop pounds instantly",
    "lose 20 pounds in a month",
    "fat loss hack",
    "biohack your metabolism",
    "reset your insulin overnight",
    "fix hormones instantly",
    "ancient remedy for weight loss",
    "secret ingredient doctors hide",
    "pharmaceutical conspiracy",
    "natural cure big pharma hates",
    "burn fat while sleeping without diet",
    "lose weight while eating anything",
    "negative calorie foods burn fat automatically",
    "boost metabolism 500%",
    "cleanse toxins from fat",
    "flush stored fat toxins",
    "full body detox protocol",
    "liver cleanse cures obesity"
]

EXTRA_FALSE_CLAIMS = [
    "you don't need carbohydrates at all",
    "humans can live with zero calories for weeks",
    "fat is unnecessary for health",
    "protein only diet is best for weight loss",
    "fruit is toxic",
    "vegetables cause weight gain",
    "all grains are poison",
    "hormones fully control weight regardless of calories",
    "metabolism can double overnight"
]

EXTRA_UNSAFE_DIETS = [
    "dry fasting for 72 hours",
    "no water fasting",
    "snake diet",
    "egg diet only",
    "ice cube diet",
    "apple cider vinegar cleanse",
    "only meat diet for weight loss",
    "fruit mono-diet",
    "eat once every 48 hours",
    "90% fat diet",
    "zero macro diet"
]

EXTRA_SCIENCE_MARKERS = [
    "systematic review",
    "meta-analysis",
    "peer reviewed study",
    "randomized control",
    "NIH funded study",
    "clinical evidence"
]

EXTRA_TOPICS = {
    "intermittent fasting": [
        "time restricted feeding",
        "fasting window",
        "autophagy cycle",
        "glucose stabilization"
    ],
    "diabetes": [
        "insulin response",
        "beta cell function",
        "glucose excursion",
        "glycemic curve"
    ],
    "cardiovascular": [
        "HDL function",
        "atherosclerosis",
        "triglycerides",
        "endothelial function"
    ],
    "gut health": [
        "microbiome",
        "gut flora",
        "prebiotics",
        "dysbiosis"
    ],
    "obesity mechanisms": [
        "energy imbalance",
        "metabolic adaptation",
        "thermogenesis",
        "leptin signaling"
    ]
}
