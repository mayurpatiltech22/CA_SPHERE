from io import BytesIO
import pandas as pd


def generate_financial_report(
    original_tb,
    adjusted_tb,
    profit_loss,
    balance_sheet,
    cash_flow
):

    output = BytesIO()

    summary = pd.DataFrame({
        "Metric": [
            "Total Revenue",
            "Total Expenses",
            "Net Profit / Loss",
            "Total Assets",
            "Total Liabilities",
            "Total Equity",
            "Trial Balance Status",
            "Balance Sheet Status"
        ],

        "Value": [
            profit_loss["total_revenue"],
            profit_loss["total_expenses"],
            profit_loss["net_profit"],
            balance_sheet["total_assets"],
            balance_sheet["total_liabilities"],
            balance_sheet["total_equity"],
            "Balanced" if abs(
                adjusted_tb["adjusted_debit"].sum()
                - adjusted_tb["adjusted_credit"].sum()
            ) < 0.01 else "Not Balanced",
            "Balanced" if balance_sheet["is_balanced"]
            else "Not Balanced"
        ]
    })

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary.to_excel(
            writer,
            sheet_name="Financial Summary",
            index=False
        )

        original_tb.to_excel(
            writer,
            sheet_name="Original Trial Balance",
            index=False
        )

        adjusted_tb.to_excel(
            writer,
            sheet_name="Adjusted Trial Balance",
            index=False
        )

        profit_loss["income"].to_excel(
            writer,
            sheet_name="Profit and Loss",
            index=False,
            startrow=2
        )

        profit_loss["expenses"].to_excel(
            writer,
            sheet_name="Profit and Loss",
            index=False,
            startrow=len(profit_loss["income"]) + 7
        )

        balance_sheet["assets"].to_excel(
            writer,
            sheet_name="Balance Sheet",
            index=False,
            startrow=2
        )

        balance_sheet["liabilities"].to_excel(
            writer,
            sheet_name="Balance Sheet",
            index=False,
            startrow=len(balance_sheet["assets"]) + 7
        )

        balance_sheet["equity"].to_excel(
            writer,
            sheet_name="Balance Sheet",
            index=False,
            startrow=(
                len(balance_sheet["assets"])
                + len(balance_sheet["liabilities"])
                + 12
            )
        )

        cash_flow.to_excel(
            writer,
            sheet_name="Cash Flow Notes",
            index=False
        )

        workbook = writer.book

        for sheet in workbook.worksheets:

            sheet.freeze_panes = "A2"

            for column_cells in sheet.columns:

                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column_cells
                )

                column_letter = column_cells[0].column_letter

                sheet.column_dimensions[
                    column_letter
                ].width = min(max_length + 3, 45)

    output.seek(0)

    return output