from ..common import read_upload, clean_columns

def extract_income_file(upload):
    return clean_columns(read_upload(upload))
