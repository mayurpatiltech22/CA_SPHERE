from io import BytesIO
import pandas as pd


def generate_payslip_report(df):

    output = BytesIO()

    summary = pd.DataFrame({
        "Metric": [
            "Total Employees",
            "Total Basic Salary",
            "Total HRA",
            "Total Allowances",
            "Total Gross Salary",
            "Total Employee PF",
            "Total Professional Tax",
            "Total TDS",
            "Total Deductions",
            "Total Net Salary"
        ],

        "Amount": [
            len(df),
            df["basic_salary"].sum(),
            df["hra"].sum(),
            df["allowances"].sum(),
            df["gross_salary"].sum(),
            df["employee_pf"].sum(),
            df["professional_tax"].sum(),
            df["tds"].sum(),
            df["total_deductions"].sum(),
            df["net_salary"].sum()
        ]
    })

    columns = [
        "employee_id",
        "employee_name",
        "department",
        "designation",
        "basic_salary",
        "hra",
        "allowances",
        "gross_salary",
        "employee_pf",
        "professional_tax",
        "tds",
        "total_deductions",
        "net_salary"
    ]

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary.to_excel(
            writer,
            sheet_name="Payroll Summary",
            index=False
        )

        df[columns].to_excel(
            writer,
            sheet_name="Employee Payslips",
            index=False
        )

        for sheet in writer.sheets.values():

            sheet.freeze_panes = "A2"

            for column_cells in sheet.columns:

                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column_cells
                )

                column_letter = column_cells[0].column_letter

                sheet.column_dimensions[
                    column_letter
                ].width = min(max_length + 3, 30)

    output.seek(0)

    return output