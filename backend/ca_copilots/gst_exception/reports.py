def gst_exception_report(reconciled):
    return reconciled[reconciled["exception"] != "matched"].copy()
