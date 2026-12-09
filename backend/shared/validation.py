import re
import math

from datetime import datetime, date
from numbers import Real


# ==========================================
# 1. REQUIRED FIELD VALIDATION
# ==========================================

def validate_required_fields(data, required_fields):
    """
    Check whether required fields are present and non-empty.
    """

    errors = []

    for field in required_fields:

        value = data.get(field)

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):

            errors.append(
                f"{field} is required"
            )

    return errors


# ==========================================
# 2. EMAIL VALIDATION
# ==========================================

def validate_email(email):
    """
    Basic email format validation.
    """

    if not isinstance(email, str):
        return False

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


# ==========================================
# 3. PAN VALIDATION
# ==========================================

def validate_pan(pan):
    """
    Validate Indian PAN format.
    """

    if not isinstance(pan, str):
        return False

    pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]$"

    return bool(
        re.fullmatch(pattern, pan.strip().upper())
    )


# ==========================================
# 4. GSTIN VALIDATION
# ==========================================

def validate_gstin(gstin):
    """
    Validate the basic 15-character GSTIN format.

    This checks format only, not registration status
    or the GSTIN checksum.
    """

    if not isinstance(gstin, str):
        return False

    pattern = (
        r"^[0-9]{2}"
        r"[A-Z]{5}[0-9]{4}[A-Z]"
        r"[A-Z0-9]Z[A-Z0-9]$"
    )

    return bool(
        re.fullmatch(pattern, gstin.strip().upper())
    )


# ==========================================
# 5. NUMERIC VALIDATION
# ==========================================

def validate_numeric(value, allow_negative=False):
    """
    Check whether a value is a valid finite number.
    """

    if isinstance(value, bool):
        return False

    if not isinstance(value, Real):
        return False

    if not math.isfinite(value):
        return False

    if not allow_negative and value < 0:
        return False

    return True


# ==========================================
# 6. DATE VALIDATION
# ==========================================

def validate_date(value, date_format="%Y-%m-%d"):
    """
    Validate date format.

    Default format: YYYY-MM-DD
    """

    if isinstance(value, datetime):
        return True

    if isinstance(value, date):
        return True

    if not isinstance(value, str):
        return False

    try:

        datetime.strptime(
            value.strip(),
            date_format
        )

        return True

    except ValueError:

        return False


# ==========================================
# 7. DATAFRAME COLUMN VALIDATION
# ==========================================

def validate_dataframe_columns(dataframe, required_columns):
    """
    Check whether required columns exist in a DataFrame.
    """

    missing_columns = []

    existing_columns = [
        str(column).strip()
        for column in dataframe.columns
    ]

    for column in required_columns:

        if column not in existing_columns:

            missing_columns.append(column)

    return {
        "valid": len(missing_columns) == 0,
        "missing_columns": missing_columns,
        "message": (
            "All required columns are present"
            if not missing_columns
            else "Some required columns are missing"
        )
    }


# ==========================================
# 8. RECORD VALIDATION
# ==========================================

def validate_record(data, required_fields=None):
    """
    Validate a dictionary containing record information.
    """

    if not isinstance(data, dict):

        return {
            "valid": False,
            "errors": ["Input must be a dictionary"]
        }

    errors = []

    if required_fields:

        errors.extend(
            validate_required_fields(
                data,
                required_fields
            )
        )

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


# ==========================================
# 9. AMOUNT VALIDATION
# ==========================================

def validate_amount(amount):
    """
    Validate financial amount.
    """

    if not validate_numeric(amount):

        return {
            "valid": False,
            "message": "Amount must be a non-negative finite number"
        }

    return {
        "valid": True,
        "message": "Amount is valid"
    }