# SABINA ERP

Custom Frappe / ERPNext application for **Sabina Collection** (Medan — Batak Ulos Handicraft & Bag Manufacturing).

## Architecture Principles
- **Zero Core Modification**: Core `frappe` and `erpnext` files are never modified.
- **Native ERPNext Integration**: Uses standard ERPNext inventory (`Bin`, `Stock Ledger Entry`), manufacturing (`BOM`, `Work Order`, `Stock Entry`), selling (`Sales Order`, `Delivery Note`, `Sales Invoice`), buying (`Purchase Order`, `Purchase Receipt`), and accounting (`Payment Entry`, `Journal Entry`, `GL Entry`).
- **Dockerized Deployment**: Reproducible MariaDB 10.6 + Redis 6.2 + ERPNext v15 LTS stack in `docker/`.

## Quick Start (Docker)
```bash
cd docker
cp .env.example .env
docker compose up -d --build
```
Once `configurator` finishes running `bench migrate`, open `http://localhost:8080`.

## Running Tests
### Offline Unit & Contract Tests (No Docker Required)
```bash
python -m unittest discover -s sabina_erp/tests -v
```

### Full Frappe Integration Tests (Inside Bench / Docker)
```bash
bench --site sabina.localhost run-tests --app sabina_erp
```
