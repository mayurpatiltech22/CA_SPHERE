# CA Co-Pilots backend starter

## Install
```bash
pip install fastapi uvicorn python-multipart pandas openpyxl pydantic
```

## Include the routers in `backend/main.py`
```python
from fastapi import FastAPI
from ca_copilots.router import router as copilot_router

app = FastAPI(title="CA AI Platform")
app.include_router(copilot_router)
```

Run from the backend directory:
```bash
uvicorn main:app --reload
```

Swagger UI: `http://127.0.0.1:8000/docs`

## Endpoints
- `POST /api/copilot/ledger-analysis/analyze` — CSV/XLSX with `account`, `debit`, `credit`
- `POST /api/copilot/expense-classification/classify` — CSV/XLSX with `description`
- `POST /api/copilot/gst-exception/reconcile` — two files; each needs `gstin`, `invoice_number`, `taxable_value`
- `POST /api/copilot/tax-computation/compute` — JSON tax working request
- `POST /api/copilot/audit-risk/analyze` — CSV/XLSX ledger
- `POST /api/copilot/financial-analysis/ratios` — JSON financial data

## Important
This is a runnable educational starter, not production accounting/tax software. Validate data, tax rules, GST rules and accounting treatment with authoritative current rules and a qualified reviewer before use. The expense classifier is a transparent keyword baseline, not a trained AI model. Tax slabs and deduction limits must be supplied for the relevant assessment year; no rates are assumed. Add authentication, authorization, tenant isolation, file-size limits, malware scanning, secure storage, audit logging and tests before handling real client data.
