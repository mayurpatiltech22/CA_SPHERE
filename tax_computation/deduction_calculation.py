def calculate_deductions(deductions, allowed_limits=None):
    """Apply explicitly configured limits; no tax-law limits are hard-coded."""
    allowed_limits = allowed_limits or {}
    result, total = {}, 0.0
    for section, amount in deductions.items():
        requested = max(float(amount), 0.0)
        allowed = min(requested, float(allowed_limits[section])) if section in allowed_limits else requested
        result[section] = {"claimed": round(requested, 2), "allowed": round(allowed, 2)}
        total += allowed
    return {"deductions": result, "total_allowed_deductions": round(total, 2)}
