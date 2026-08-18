# Watchalot local demo

Watchalot is a local, synthetic Django/React demonstration of watch community,
collection, marketplace offer, and non-binding transaction workflows. It is not
a payment, KYC, authentication, valuation, shipping, or marketplace service.

The separate closed-beta production foundation is fail-closed and does not
activate marketplace or provider capabilities; see docs/PRODUCTION_CLOSED_BETA.md.

Create `.venv`, install `backend/requirements-dev.txt`, run `backend/manage.py
migrate`, then `backend/manage.py seed_demo`. Run Django only on loopback and
start Vite from `frontend/`. See [docs/LOCAL_DEMO.md](docs/LOCAL_DEMO.md).
