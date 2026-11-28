# SABINA ERP — Installation & Deployment Guide

## Prerequisites
- **Docker Desktop** (Windows 11 with WSL2 backend) or **Linux Server (Ubuntu 22.04 LTS)** with Docker Engine + Docker Compose v2.
- Minimum **4 GB RAM** and **20 GB free disk space**.

## Option A: One-Command Docker Deployment (Recommended)
```bash
cd sabina_erp/docker
cp .env.example .env
docker compose up -d --build
```

Monitor initialization & `bench migrate`:
```bash
docker compose logs -f configurator
```

Once `configurator` prints `[SABINA ERP] Initialization complete.`, open:
- **URL:** `http://localhost:8080`
- **Username:** `Administrator`
- **Password:** value of `ADMIN_PASSWORD` in `.env` (default: `SabinaAdmin#2026`).

## Option B: Installing into an Existing Frappe Bench (v15/v16)
```bash
cd /path/to/frappe-bench
bench get-app /path/to/sabina_erp
bench --site sabina.localhost install-app sabina_erp
bench --site sabina.localhost migrate
bench --site sabina.localhost build --app sabina_erp
bench restart
```

## Running Automated Tests
1. **Offline Unit & End-to-End Business Logic Tests (Python 3.10+):**
   ```bash
   cd sabina_erp
   python -m unittest discover -s sabina_erp/tests -v
   ```
2. **Frappe Site Integration Tests (inside Bench / Docker):**
   ```bash
   docker compose exec backend bench --site sabina.localhost run-tests --app sabina_erp
   ```
