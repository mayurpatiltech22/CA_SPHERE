from fastapi import APIRouter

from .ledger_analysis.routes import router as ledger_router
from .expense_classification.routes import router as expense_router
from .gst_exception.routes import router as gst_router
from .tax_computation.routes import router as tax_router
from .audit_risk.routes import router as audit_router
from .financial_analysis.routes import router as financial_router

from .report_export import router as report_router


router = APIRouter(prefix="/api/copilot")

for child in (
    ledger_router,
    expense_router,
    gst_router,
    tax_router,
    audit_router,
    financial_router,
    report_router
):
    router.include_router(child)