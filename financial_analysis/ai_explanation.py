"""Safe deterministic explanations. Replace/extend with a configured AI provider later."""
def explain_ratios(ratios):
    explanations = []
    for name, value in ratios.items():
        if value is None:
            explanations.append(f"{name}: unavailable because its denominator is zero.")
        else:
            explanations.append(f"{name}: calculated value is {value}. Interpret against industry, period and accounting policy.")
    return explanations
