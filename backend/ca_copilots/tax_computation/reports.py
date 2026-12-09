def build_tax_working(gross_income, deduction_result, taxable_income, estimated_tax=None):
    return {"gross_income": round(float(gross_income), 2),
            "total_allowed_deductions": deduction_result["total_allowed_deductions"],
            "taxable_income": round(float(taxable_income), 2),
            "estimated_tax_before_credits": estimated_tax,
            "status": "draft_for_CA_review"}
