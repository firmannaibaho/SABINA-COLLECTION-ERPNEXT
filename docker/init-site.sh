#!/usr/bin/env bash
set -euo pipefail

SITE_NAME="${SITE_NAME:-sabina.localhost}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-sabina_root_2026}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-SabinaAdmin#2026}"

cd /home/frappe/frappe-bench

# Ensure sites/apps.txt has clean newline-separated entries (prevents erpnextsabina_erp concat)
printf "frappe\nerpnext\nsabina_erp\n" > /home/frappe/frappe-bench/sites/apps.txt

# Configure common site settings for Docker services
bench set-config -g db_host db
bench set-config -gp db_port 3306
bench set-config -g redis_cache redis://redis-cache:6379
bench set-config -g redis_queue redis://redis-queue:6379
bench set-config -g redis_socketio redis://redis-queue:6379

# Ensure sabina_erp is installed in Python env
/home/frappe/frappe-bench/env/bin/pip install --no-cache-dir --no-deps -e /home/frappe/frappe-bench/apps/sabina_erp

# Publish sabina_erp static assets (CSS, JS, logo, 12 studio product photos) into shared sites/assets for Nginx
mkdir -p /home/frappe/frappe-bench/sites/assets/sabina_erp
cp -rf /home/frappe/frappe-bench/apps/sabina_erp/sabina_erp/public/. /home/frappe/frappe-bench/sites/assets/sabina_erp/

if [ ! -d "sites/${SITE_NAME}" ]; then
    echo "[SABINA ERP] Creating site ${SITE_NAME}..."
    bench new-site "${SITE_NAME}" \
        --mariadb-user-host-login-scope='%' \
        --db-root-password="${DB_ROOT_PASSWORD}" \
        --admin-password="${ADMIN_PASSWORD}" \
        --install-app erpnext \
        --install-app sabina_erp
    bench use "${SITE_NAME}"
else
    echo "[SABINA ERP] Site ${SITE_NAME} exists. Running migrations..."
    bench --site "${SITE_NAME}" install-app sabina_erp || true
fi

bench --site "${SITE_NAME}" migrate
bench --site "${SITE_NAME}" clear-cache
echo "[SABINA ERP] Initialization complete."
