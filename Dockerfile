# ====================================================================
# Multi-stage Production Dockerfile for Frappe + ERPNext (PostgreSQL)
# ====================================================================
# Extends official ERPNext v15 with PostgreSQL client tooling,
# psycopg2 PostgreSQL adapter, and automated lifecycle scripts.
# ====================================================================

ARG ERPNEXT_IMAGE_TAG=version-16
FROM frappe/erpnext:${ERPNEXT_IMAGE_TAG} AS base

USER root

# Install system dependencies (PostgreSQL client tooling, curl, ca-certificates)
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Switch to non-root frappe user (UID 1000)
USER frappe
WORKDIR /home/frappe/frappe-bench

# Verify and ensure psycopg2-binary and print_designer deps are present in the bench virtual environment
RUN /home/frappe/frappe-bench/env/bin/pip install --no-cache-dir \
    -i https://pypi.tuna.tsinghua.edu.cn/simple \
    psycopg2-binary \
    "PyQRCode~=1.2.1" \
    "pypng~=0.20220715.0" \
    "python-barcode~=0.15.1" \
    websockets \
    distro \
    "twilio==8.5.0" \
    "bleach~=6.4.0" \
    "textblob==0.18.0.post0" \
    "pandas~=2.3.3" \
    "SQLAlchemy==2.0.41" \
    "python-telegram-bot==21.4" \
    "ibis-framework[duckdb,mysql,sqlite,clickhouse,postgres]~=11.0.0" \
    "psycopg[binary]" \
    "pysocks~=1.7.1" \
    "xmltodict~=0.15.1" \
    "paytmchecksum~=1.7.0" \
    "razorpay~=2.0.0" \
    "stripe~=10.12.0" \
    "braintree~=4.20.0" \
    "pycryptodome>=3.18.0,<4.0.0" \
    "gocardless-pro~=1.22.0"

# Copy helper scripts
COPY --chown=frappe:frappe scripts/ /home/frappe/frappe-bench/scripts/
RUN chmod +x /home/frappe/frappe-bench/scripts/*.sh /home/frappe/frappe-bench/scripts/*.py

# Apply automated PostgreSQL compatibility patches to framework & apps
RUN /home/frappe/frappe-bench/env/bin/python /home/frappe/frappe-bench/scripts/apply-postgres-patches.py

# Set environment
ENV PATH="/home/frappe/frappe-bench/env/bin:${PATH}"
ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["/home/frappe/frappe-bench/scripts/docker-entrypoint.sh"]
CMD ["gunicorn", "-b", "0.0.0.0:8000", "-w", "2", "-t", "120", "frappe.app:application", "--preload"]
