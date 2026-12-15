# Architecture

Style: modular monolith. Why: `docs/decisions/0001-modular-monolith.md`.

| Module | Owns | Files | Public interface | May use |
| --- | --- | --- | --- | --- |
| catalog | Products, prices, stock | `src/shop/catalog/` | `shop.catalog.api` | none |
| orders | Carts, orders, totals | `src/shop/orders/` | `shop.orders.api` | catalog |
