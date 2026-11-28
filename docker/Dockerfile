ARG ERPNEXT_VERSION=v15
FROM frappe/erpnext:${ERPNEXT_VERSION}

USER frappe
WORKDIR /home/frappe/frappe-bench

# Copy SABINA ERP custom application into bench apps directory
COPY --chown=frappe:frappe . /home/frappe/frappe-bench/apps/sabina_erp

# Install sabina_erp Python package in editable mode inside bench virtualenv
RUN /home/frappe/frappe-bench/env/bin/pip install --no-cache-dir --no-deps -e /home/frappe/frappe-bench/apps/sabina_erp && \
    printf "frappe\nerpnext\nsabina_erp\n" > /home/frappe/frappe-bench/sites/apps.txt
