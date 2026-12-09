def calculate_gst(
    taxable_value,
    gst_rate,
    supplier_gstin,
    place_of_supply
):

    taxable_value = float(taxable_value)

    gst_rate = float(gst_rate)

    supplier_state = str(supplier_gstin)[:2]

    destination_state = str(place_of_supply).zfill(2)

    total_gst = round(
        taxable_value * gst_rate / 100,
        2
    )

    cgst = 0.0
    sgst = 0.0
    igst = 0.0

    if supplier_state == destination_state:

        cgst = round(total_gst / 2, 2)

        sgst = round(total_gst - cgst, 2)

    else:

        igst = total_gst

    return {

        "taxable_value": round(taxable_value, 2),

        "gst_rate": gst_rate,

        "cgst": cgst,

        "sgst": sgst,

        "igst": igst,

        "total_gst": total_gst,

        "invoice_total": round(
            taxable_value + total_gst,
            2
        )

    }