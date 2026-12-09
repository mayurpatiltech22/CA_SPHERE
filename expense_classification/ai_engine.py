"""Optional AI integration point. This baseline uses transparent keyword rules.
Connect an LLM here later; never treat its output as approved bookkeeping."""
KEYWORDS = {
    "salary": ["salary", "payroll", "wages"],
    "rent": ["rent", "lease"],
    "travel": ["flight", "hotel", "taxi", "travel", "train"],
    "utilities": ["electricity", "internet", "water", "telephone"],
    "office_supplies": ["stationery", "paper", "printer", "office supply"],
    "professional_fees": ["consultant", "professional fee", "legal fee", "audit fee"],
    "repairs_and_maintenance": ["repair", "maintenance", "servicing"],
    "marketing": ["advertising", "marketing", "promotion"],
}

def classify_description(description):
    text = str(description).lower()
    for category, words in KEYWORDS.items():
        if any(word in text for word in words):
            return {"category": category, "confidence": 0.85, "method": "keyword_rule"}
    return {"category": "needs_review", "confidence": 0.25, "method": "fallback"}
