def match_transactions(bank_df, ledger_df):

    matched = []

    unmatched_bank = []

    used_ledger_indices = set()

    for bank_index, bank_row in bank_df.iterrows():

        match_index = None
        match_method = None

        bank_reference = str(
            bank_row["reference"]
        ).strip()

        # First: Match using reference and amount

        if bank_reference:

            candidates = ledger_df[
                (
                    ledger_df["reference"].astype(str).str.strip()
                    == bank_reference
                )
                &
                (
                    ledger_df["amount"]
                    == bank_row["amount"]
                )
            ]

            candidates = candidates[
                ~candidates.index.isin(used_ledger_indices)
            ]

            if not candidates.empty:

                match_index = candidates.index[0]

                match_method = "Reference + Amount"

        # Second: Match using amount and date

        if match_index is None:

            candidates = ledger_df[
                (
                    ledger_df["amount"]
                    == bank_row["amount"]
                )
                &
                (
                    ledger_df["date"]
                    == bank_row["date"]
                )
            ]

            candidates = candidates[
                ~candidates.index.isin(used_ledger_indices)
            ]

            if not candidates.empty:

                match_index = candidates.index[0]

                match_method = "Amount + Date"

        if match_index is not None:

            ledger_row = ledger_df.loc[match_index]

            used_ledger_indices.add(match_index)

            matched.append({

                "bank_date": str(bank_row["date"].date()),

                "bank_amount": float(bank_row["amount"]),

                "bank_reference": bank_reference,

                "ledger_date": str(ledger_row["date"].date()),

                "ledger_amount": float(ledger_row["amount"]),

                "ledger_reference": str(ledger_row["reference"]),

                "match_method": match_method,

                "status": "Matched"

            })

        else:

            unmatched_bank.append({

                "date": str(bank_row["date"].date()),

                "amount": float(bank_row["amount"]),

                "reference": bank_reference,

                "description": str(bank_row["description"]),

                "status": "Unmatched"

            })

    unmatched_ledger = []

    for ledger_index, row in ledger_df.iterrows():

        if ledger_index not in used_ledger_indices:

            unmatched_ledger.append({

                "date": str(row["date"].date()),

                "amount": float(row["amount"]),

                "reference": str(row["reference"]),

                "description": str(row["description"]),

                "status": "Unmatched"

            })

    return {

        "matched_transactions": matched,

        "unmatched_bank_transactions": unmatched_bank,

        "unmatched_ledger_transactions": unmatched_ledger

    }