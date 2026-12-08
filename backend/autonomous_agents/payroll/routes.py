from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse

from .employee_data import (
    load_employee_data,
    validate_employee_data
)

from .salary_calculation import calculate_gross_salary

from .deductions import calculate_deductions

from .payslip import generate_payslip_report

from ..invoice_processing.upload import (
    save_uploaded_file,
    delete_temp_files
)


router = APIRouter()


def process_payroll_file(file_path):

    df = load_employee_data(file_path)

    df = validate_employee_data(df)

    df = calculate_gross_salary(df)

    df = calculate_deductions(df)

    return df


@router.post("/payroll/process")
async def process_payroll(
    employee_file: UploadFile = File(...)
):

    file_path = None

    try:

        file_path = save_uploaded_file(
            employee_file,
            [".csv", ".xlsx", ".xls"]
        )

        df = process_payroll_file(file_path)

        return {
            "status": "success",
            "message": "Payroll processed successfully",

            "summary": {
                "total_employees": int(len(df)),

                "total_gross_salary": round(
                    float(df["gross_salary"].sum()), 2
                ),

                "total_pf": round(
                    float(df["employee_pf"].sum()), 2
                ),

                "total_professional_tax": round(
                    float(df["professional_tax"].sum()), 2
                ),

                "total_tds": round(
                    float(df["tds"].sum()), 2
                ),

                "total_deductions": round(
                    float(df["total_deductions"].sum()), 2
                ),

                "total_net_salary": round(
                    float(df["net_salary"].sum()), 2
                )
            }
        }

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    finally:

        if file_path:
            delete_temp_files([file_path])


@router.post("/payroll/download-report")
async def download_payroll_report(
    employee_file: UploadFile = File(...)
):

    file_path = None

    try:

        file_path = save_uploaded_file(
            employee_file,
            [".csv", ".xlsx", ".xls"]
        )

        df = process_payroll_file(file_path)

        report = generate_payslip_report(df)

        return StreamingResponse(
            report,
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            headers={
                "Content-Disposition":
                "attachment; filename=payroll_report.xlsx"
            }
        )

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    finally:

        if file_path:
            delete_temp_files([file_path])