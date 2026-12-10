from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from autonomous_agents.bank_reconciliation.routes import router as bank_router

from autonomous_agents.invoice_processing.routes import router as invoice_router

from autonomous_agents.gst_return.routes import router as gst_router

from autonomous_agents.tds_reconciliation.routes import router as tds_router

from autonomous_agents.payroll.routes import router as payroll_router

from autonomous_agents.financial_statements.routes import router as financial_router

from shared.routes.auth_routes import router as auth_router

from shared.routes.storage_routes import router as storage_router

from shared.routes.dashboard_routes import router as dashboard_router

from ca_copilots.router import router as copilot_router

app = FastAPI(
    title="CA AI Platform",
    description="AI Powered Accounting and CA Automation Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CA AI Platform",
        "status": "Running"
    }


@app.get("/health")
def health():
    return {"status": "Healthy"}


app.include_router(
    bank_router,
    prefix="/api/autonomous"
)

app.include_router(
    invoice_router,
    prefix="/api/autonomous"
)

app.include_router(
    gst_router,
    prefix="/api/autonomous"
)

app.include_router(tds_router, prefix="/api/autonomous")

app.include_router(payroll_router, prefix="/api/autonomous")

app.include_router(financial_router, prefix="/api/autonomous")

# ==========================================
# AUTHENTICATION ROUTES
# ==========================================

app.include_router(auth_router)

app.include_router(storage_router)

app.include_router(dashboard_router)

# ==========================================
# CA CO-PILOT ROUTES
# ==========================================

app.include_router(copilot_router)