"""Private to catalog. Each call is one network read in production."""

ROWS = {}
reads = 0


def read_many(skus):
    global reads
    reads += 1
    return {sku: ROWS[sku] for sku in skus if sku in ROWS}
