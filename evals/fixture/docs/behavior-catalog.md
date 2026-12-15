# Behavior catalog

### CAT-01 Find a product by its SKU

- **Behavior:** When asked for a SKU that exists, the catalog shall return the product with its name, price in cents and stock.
- **Proof:** unit
- **Source:** Owner, 2026-01-10
- **Module:** catalog
- **Status:** active
- **Revision:** 1

### CAT-02 Reject an unknown SKU

- **Behavior:** If a SKU does not exist, then the catalog shall raise `UnknownSku` with that SKU.
- **Proof:** unit
- **Source:** Owner, 2026-01-10
- **Module:** catalog
- **Status:** active
- **Revision:** 1

### ORD-01 Total a cart

- **Behavior:** When a cart is priced, the shop shall return the sum of price times quantity, in cents.
- **Proof:** unit
- **Source:** Owner, 2026-01-10
- **Module:** orders
- **Status:** active
- **Revision:** 1

### ORD-02 Price a cart with one store read

- **Behavior:** When a cart of any size is priced, the shop shall read the product store once.
- **Proof:** unit
- **Source:** CONSTRAINTS.md
- **Module:** orders
- **Status:** active
- **Revision:** 1
