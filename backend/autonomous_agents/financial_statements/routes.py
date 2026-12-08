from typing import Optional

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from fastapi.responses import StreamingResponse

from .trial_balance import (
    load_trial_balance,
    validate_trial_balance,
    check_trial_balance
)

from .adjustments import (
    load_adjustments,
    apply_adjustments
)

from .profit_loss import generate_profit_loss

from .balance_sheet import generate_balance_sheet

from .cash_flow import generate_cash_flow_notes

from .reports import generate_financial_report

from ..invoice_processing.upload import (
    save_uploaded_file,
    delete_temp_files
)


router = APIRouter()


def process_financial_statements(
    trial_balance_path,
    adjustments_path=None
):

    # Load and validate Trial Balance
    original_tb = load_trial_balance(trial_balance_path)

    original_tb = validate_trial_balance(original_tb)

    original_check = check_trial_balance(original_tb)

    if not original_check["is_balanced"]:

        raise ValueError(
            "Original Trial Balance is not balanced. "
            f"Debit: {original_check['total_debit']}, "
            f"Credit: {original_check['total_credit']}"
        )

    # Load optional adjustments
    adjustments = None

    if adjustments_path:

        adjustments = load_adjustments(adjustments_path)

    # Apply adjustments
    adjusted_tb = apply_adjustments(
        original_tb,
        adjustments
    )

    adjusted_check = {
        "total_debit": float(
            adjusted_tb["adjusted_debit"].sum()
        ),
        "total_credit": float(
            adjusted_tb["adjusted_credit"].sum()
        )
    }

    adjusted_check["is_balanced"] = abs(
        adjusted_check["total_debit"]
        - adjusted_check["total_credit"]
    ) < 0.01

    if not adjusted_check["is_balanced"]:

        raise ValueError(
            "Adjusted Trial Balance is not balanced."
        )

    # Generate Profit and Loss
    profit_loss = generate_profit_loss(adjusted_tb)

    # Generate Balance Sheet
    balance_sheet = generate_balance_sheet(
        adjusted_tb,
        profit_loss["net_profit"]
    )

    # Generate Cash Flow Notes
    cash_flow = generate_cash_flow_notes()

    return {
        "original_tb": original_tb,
        "adjusted_tb": adjusted_tb,
        "original_check": original_check,
        "adjusted_check": adjusted_check,
        "profit_loss": profit_loss,
        "balance_sheet": balance_sheet,
        "cash_flow": cash_flow
    }


@router.post("/financial-statements/generate")
async def generate_statements(
    trial_balance_file: UploadFile = File(...),
    adjustments_file: Optional[UploadFile] = File(None)
):

    file_paths = []

    try:

        trial_balance_path = save_uploaded_file(
            trial_balance_file,
            [".csv", ".xlsx", ".xls"]
        )

        file_paths.append(trial_balance_path)

        adjustments_path = None

        if adjustments_file:

            adjustments_path = save_uploaded_file(
                adjustments_file,
                [".csv", ".xlsx", ".xls"]
            )

            file_paths.append(adjustments_path)

        result = process_financial_statements(
            trial_balance_path,
            adjustments_path
        )

        return {
            "status": "success",

            "message": "Financial statements generated successfully",

            "trial_balance": result["original_check"],

            "adjusted_trial_balance": {
                "total_debit": round(
                    result["adjusted_check"]["total_debit"], 2
                ),
                "total_credit": round(
                    result["adjusted_check"]["total_credit"], 2
                ),
                "is_balanced": result["adjusted_check"]["is_balanced"]
            },

            "profit_and_loss": {
                "total_revenue": result["profit_loss"]["total_revenue"],
                "total_expenses": result["profit_loss"]["total_expenses"],
                "net_profit": result["profit_loss"]["net_profit"]
            },

            "balance_sheet": {
                "total_assets": result["balance_sheet"]["total_assets"],
                "total_liabilities": result["balance_sheet"]["total_liabilities"],
                "total_equity": result["balance_sheet"]["total_equity"],
                "difference": result["balance_sheet"]["difference"],
                "is_balanced": result["balance_sheet"]["is_balanced"]
            },

            "cash_flow": (
                "Detailed cash flow statement requires "
                "additional financial data."
            )
        }

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    finally:

        delete_temp_files(file_paths)


@router.post("/financial-statements/download-report")
async def download_financial_report(
    trial_balance_file: UploadFile = File(...),
    adjustments_file: Optional[UploadFile] = File(None)
):

    file_paths = []

    try:

        trial_balance_path = save_uploaded_file(
            trial_balance_file,
            [".csv", ".xlsx", ".xls"]
        )

        file_paths.append(trial_balance_path)

        adjustments_path = None

        if adjustments_file:

            adjustments_path = save_uploaded_file(
                adjustments_file,
                [".csv", ".xlsx", ".xls"]
            )

            file_paths.append(adjustments_path)

        result = process_financial_statements(
            trial_balance_path,
            adjustments_path
        )

        report = generate_financial_report(
            result["original_tb"],
            result["adjusted_tb"],
            result["profit_loss"],
            result["balance_sheet"],
            result["cash_flow"]
        )

        return StreamingResponse(
            report,
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            headers={
                "Content-Disposition":
                "attachment; filename=financial_statements.xlsx"
            }
        )

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    finally:

        delete_temp_files(file_paths)