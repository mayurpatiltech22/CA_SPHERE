import pandas as pd

from shared.validation import (
    validate_required_fields,
    validate_email,
    validate_pan,
    validate_gstin,
    validate_numeric,
    validate_date,
    validate_dataframe_columns,
    validate_record,
    validate_amount
)


def test_validation():

    print("\n========== CA_SPHERE VALIDATION TEST ==========")

    # 1. Required fields
    print("\n1. Testing required fields...")

    data = {
        "invoice_number": "INV001",
        "client_name": "ABC Limited"
    }

    result = validate_required_fields(
        data,
        ["invoice_number", "client_name"]
    )

    assert result == []

    print("PASS: Required fields validation")

    # 2. Email
    print("\n2. Testing email validation...")

    assert validate_email("test@example.com")
    assert not validate_email("invalid-email")

    print("PASS: Email validation")

    # 3. PAN
    print("\n3. Testing PAN validation...")

    assert validate_pan("ABCDE1234F")
    assert not validate_pan("12345ABCDE")

    print("PASS: PAN validation")

    # 4. GSTIN
    print("\n4. Testing GSTIN validation...")

    assert validate_gstin("27AAPFU0939F1ZV")
    assert not validate_gstin("INVALIDGSTIN")

    print("PASS: GSTIN format validation")

    # 5. Numeric values
    print("\n5. Testing numeric validation...")

    assert validate_numeric(15000)
    assert validate_numeric(15000.50)
    assert not validate_numeric(-15000)
    assert not validate_numeric(float("nan"))

    print("PASS: Numeric validation")

    # 6. Date
    print("\n6. Testing date validation...")

    assert validate_date("2026-12-09")
    assert not validate_date("2026-15-45")

    print("PASS: Date validation")

    # 7. DataFrame columns
    print("\n7. Testing DataFrame columns...")

    dataframe = pd.DataFrame({
        "Invoice_ID": ["INV001"],
        "Amount": [15000],
        "Client": ["ABC Limited"]
    })

    result = validate_dataframe_columns(
        dataframe,
        ["Invoice_ID", "Amount"]
    )

    assert result["valid"]

    print("PASS: DataFrame column validation")

    # 8. Record validation
    print("\n8. Testing record validation...")

    result = validate_record(
        {
            "invoice_number": "INV001",
            "amount": 15000
        },
        ["invoice_number", "amount"]
    )

    assert result["valid"]

    print("PASS: Record validation")

    # 9. Amount validation
    print("\n9. Testing amount validation...")

    assert validate_amount(25000)["valid"]
    assert not validate_amount(-500)["valid"]

    print("PASS: Amount validation")

    print("\n==============================================")
    print("SUCCESS: ALL VALIDATION TESTS PASSED!")
    print("==============================================")


if __name__ == "__main__":
    test_validation()