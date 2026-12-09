from ..common import read_upload, clean_columns

def extract_ledger(upload):
    return clean_columns(read_upload(upload))
