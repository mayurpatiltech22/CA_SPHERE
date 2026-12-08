from .extraction import extract_transactions
from .validation import validate_transactions
from .matching_engine import match_transactions


def perform_reconciliation(bank_file, ledger_file):

    # Extract data

    bank_df = extract_transactions(bank_file)

    ledger_df = extract_transactions(ledger_file)

    # Validate data

    bank_df = validate_transactions(
        bank_df,
        "Bank Statement"
    )

    ledger_df = validate_transactions(
        ledger_df,
        "Accounting Ledger"
    )

    # Match transactions

    result = match_transactions(
        bank_df,
        ledger_df
    )

    matched = result["matched_transactions"]

    unmatched_bank = result["unmatched_bank_transactions"]

    unmatched_ledger = result["unmatched_ledger_transactions"]

    # Generate summary

    result["summary"] = {

        "bank_transactions": len(bank_df),

        "ledger_transactions": len(ledger_df),

        "matched": len(matched),

        "unmatched_bank": len(unmatched_bank),

        "unmatched_ledger": len(unmatched_ledger)

    }

    return result