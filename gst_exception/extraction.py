from ..common import read_upload, clean_columns

def extract_gst_file(upload):
    return clean_columns(read_upload(upload))
