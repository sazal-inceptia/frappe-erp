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

# Verify and ensure psycopg2-binary is present in the bench virtual environment
RUN /home/frappe/frappe-bench/env/bin/pip install --no-cache-dir psycopg2-binary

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
