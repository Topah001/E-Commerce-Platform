# E-Commerce Platform

A local storefront with catalog, account sessions, browser cart, and SQLite order records. The server recomputes all prices from the product catalog during checkout.

## Run
Python 3.10+, no dependencies. Run `python app.py`; open http://127.0.0.1:8000. Database is generated under ignored `data/`.

## Demo warning
Checkout records a sample order; it **does not charge money**. No payment details are requested or processed. This loopback-only demo has no inventory, shipping, or taxes, and is not for real commerce or public hosting. Use demo-only passwords.

## Tests
`python -m unittest discover -s tests -v`
