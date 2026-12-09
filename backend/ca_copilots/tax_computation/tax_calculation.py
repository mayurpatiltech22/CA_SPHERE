def calculate_taxable_income(gross_income, total_allowed_deductions):
    return round(max(float(gross_income) - float(total_allowed_deductions), 0.0), 2)

def calculate_tax_from_slabs(taxable_income, slabs):
    """slabs: ordered list of {'upto': number or None, 'rate': decimal}.
    This generic progressive calculator requires verified, assessment-year-specific slabs."""
    remaining = max(float(taxable_income), 0.0)
    lower = 0.0
    tax = 0.0
    for slab in slabs:
        upper = slab.get("upto")
        rate = float(slab["rate"])
        band = remaining if upper is None else max(min(remaining, float(upper) - lower), 0.0)
        tax += band * rate
        remaining -= band
        if upper is not None:
            lower = float(upper)
        if remaining <= 0:
            break
    if remaining > 0:
        raise ValueError("Tax slabs do not cover the full taxable income.")
    return round(tax, 2)
