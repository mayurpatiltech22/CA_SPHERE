import pandas as pd


def generate_cash_flow_notes():

    notes = pd.DataFrame({
        "Section": [
            "Operating Activities",
            "Investing Activities",
            "Financing Activities",
            "Net Change in Cash",
            "Additional Data Required"
        ],

        "Details": [
            "Requires operating profit, non-cash adjustments "
            "and working capital changes.",

            "Requires purchase and sale details of fixed assets "
            "and investments.",

            "Requires loan transactions, share capital changes "
            "and dividend payments.",

            "Requires opening and closing cash and cash-equivalent "
            "balances.",

            "Opening and closing balances, depreciation, "
            "working capital movements and investing/financing "
            "transaction details."
        ],

        "Status": [
            "Additional Data Required",
            "Additional Data Required",
            "Additional Data Required",
            "Additional Data Required",
            "Not Available in Trial Balance"
        ]
    })

    return notes