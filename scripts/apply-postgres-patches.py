#!/usr/bin/env python3
"""
====================================================================
scripts/apply-postgres-patches.py
====================================================================
Automated, idempotent PostgreSQL compatibility patches for Frappe
and ERPNext. Resolves SQL dialect differences (GROUP BY, string literals,
JSON parsing, and DISTINCT ORDER BY) without affecting MariaDB compatibility.
====================================================================
"""

import sys
import os

BENCH_DIR = os.environ.get("BENCH_DIR", "/home/frappe/frappe-bench")

def patch_file(filepath, target, replacement, desc):
    if not os.path.exists(filepath):
        print(f"[-] File not found: {filepath}")
        return False

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    if replacement in content:
        print(f"[+] Already patched: {desc}")
        return True

    if target in content:
        content = content.replace(target, replacement, 1)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[+] Successfully applied patch: {desc}")
        return True
    else:
        print(f"[!] Target snippet not found in {filepath} for: {desc}")
        return False

def main():
    print("=" * 65)
    print(" Applying PostgreSQL Compatibility Patches to Frappe & ERPNext")
    print("=" * 65)

    # ------------------------------------------------------------------
    # 1. Patch Frappe: validate_link_filters JSON parsing in PostgreSQL
    # ------------------------------------------------------------------
    doctype_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/core/doctype/doctype/doctype.py")
    patch_file(
        doctype_py,
        """\t\ttry:
\t\t\tlink_filters = json.loads(link_filters_value)""",
        """\t\ttry:
\t\t\tif isinstance(link_filters_value, (dict, list)):
\t\t\t\tlink_filters = link_filters_value
\t\t\telse:
\t\t\t\tlink_filters = json.loads(link_filters_value)""",
        "Frappe: link_filters JSON parsing compatibility"
    )

    # ------------------------------------------------------------------
    # 1b. Patch Frappe: postgres/schema.py ALTER COLUMN TYPE USING clause
    # ------------------------------------------------------------------
    pg_schema_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/database/postgres/schema.py")
    patch_file(
        pg_schema_py,
        """\t\tfor col in self.change_type:
\t\t\tusing_clause = ""
\t\t\tif col.fieldtype in ("Datetime"):
\t\t\t\t# The USING option of SET DATA TYPE can actually specify any expression
\t\t\t\t# involving the old values of the row
\t\t\t\t# read more https://www.postgresql.org/docs/9.1/sql-altertable.html
\t\t\t\tusing_clause = f"USING {col.fieldname}::timestamp without time zone"
\t\t\telif col.fieldtype == "Check":
\t\t\t\tusing_clause = f"USING {col.fieldname}::smallint"

\t\t\tquery.append(
\t\t\t\t"ALTER COLUMN `{}` TYPE {} {}".format(
\t\t\t\t\tcol.fieldname,
\t\t\t\t\tget_definition(col.fieldtype, precision=col.precision, length=col.length),
\t\t\t\t\tusing_clause,
\t\t\t\t)
\t\t\t)""",
        """\t\tfor col in self.change_type:
\t\t\tcol_def = get_definition(col.fieldtype, precision=col.precision, length=col.length)
\t\t\tusing_clause = f"USING `{col.fieldname}`::{col_def}"
\t\t\tif col.fieldtype in ("Datetime",):
\t\t\t\tusing_clause = f"USING `{col.fieldname}`::timestamp without time zone"
\t\t\telif col.fieldtype == "Check":
\t\t\t\tusing_clause = f"USING `{col.fieldname}`::smallint"

\t\t\tquery.append(
\t\t\t\t"ALTER COLUMN `{}` TYPE {} {}".format(
\t\t\t\t\tcol.fieldname,
\t\t\t\t\tcol_def,
\t\t\t\t\tusing_clause,
\t\t\t\t)
\t\t\t)""",
        "Frappe: postgres schema alter column type USING cast"
    )

    # ------------------------------------------------------------------
    # 1c. Patch Frappe: query.py ignore order_by in PostgreSQL aggregate queries
    # ------------------------------------------------------------------
    pg_query_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/database/query.py")
    patch_file(
        pg_query_py,
        """\t\tif order_by:
\t\t\tif not (
\t\t\t\tself.is_postgres and is_select and (distinct or group_by)
\t\t\t):  # ignore in Postgres since order by fields need to appear in select distinct
\t\t\t\tself.apply_order_by(order_by)
\t\t\telse:
\t\t\t\twarnings.warn(
\t\t\t\t\t(
\t\t\t\t\t\t"ORDER BY fields have been ignored because PostgreSQL requires them to "
\t\t\t\t\t\t"appear in the SELECT list when using DISTINCT or GROUP BY."
\t\t\t\t\t),
\t\t\t\t\tUserWarning,
\t\t\t\t\tstacklevel=2,
\t\t\t\t)""",
        """\t\tif order_by:
\t\t\thas_aggregate = any(getattr(f, "is_aggregate", False) for f in getattr(self, "fields", []))
\t\t\tif not (
\t\t\t\tself.is_postgres and is_select and (distinct or group_by or (has_aggregate and not group_by))
\t\t\t):  # ignore in Postgres since order by fields need to appear in select distinct or aggregate queries
\t\t\t\tself.apply_order_by(order_by)
\t\t\telse:
\t\t\t\twarnings.warn(
\t\t\t\t\t(
\t\t\t\t\t\t"ORDER BY fields have been ignored because PostgreSQL requires them to "
\t\t\t\t\t\t"appear in the SELECT list when using DISTINCT, GROUP BY, or AGGREGATE."
\t\t\t\t\t),
\t\t\t\t\tUserWarning,
\t\t\t\t\tstacklevel=2,
\t\t\t\t)""",
        "Frappe: query.py ignore ORDER BY in PostgreSQL aggregate queries"
    )

    # ------------------------------------------------------------------
    # 1d. Patch Frappe: database.py get_values ignore default order_by for aggregates
    # ------------------------------------------------------------------
    pg_database_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/database/database.py")
    patch_file(
        pg_database_py,
        """\t\tif distinct:
\t\t\torder_by = None""",
        """\t\tif distinct or any(isinstance(f, dict) or getattr(f, "is_aggregate", False) for f in (fieldname if isinstance(fieldname, (list, tuple)) else [fieldname])):
\t\t\torder_by = None""",
        "Frappe: database.py get_values ignore default order_by for aggregates"
    )

    # ------------------------------------------------------------------
    # 1e. Patch Frappe: postgres/database.py strip MySQL index hints, CURRENT_DATE(), and 0000-00-00
    # ------------------------------------------------------------------
    pg_db_postgres_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/database/postgres/database.py")
    patch_file(
        pg_db_postgres_py,
        r'''FROM_TAB_PATTERN = re.compile(r"from tab([\w-]*)", flags=re.IGNORECASE)''',
        r'''FROM_TAB_PATTERN = re.compile(r"from tab([\w-]*)", flags=re.IGNORECASE)
INDEX_HINT_PATTERN = re.compile(r"\s+(?:FORCE|USE|IGNORE)\s+INDEX\s*\([^)]*\)", flags=re.IGNORECASE)
CURRENT_DATE_PATTERN = re.compile(r"\bCURRENT_DATE\(\)", flags=re.IGNORECASE)
ZERO_DATE_IFNULL_NE = re.compile(r"""ifnull\(([^,]+),\s*['"]0000-00-00['"]\)\s*(?:!=|<>)\s*['"]0000-00-00['"]""", flags=re.IGNORECASE)
ZERO_DATE_IFNULL_EQ = re.compile(r"""ifnull\(([^,]+),\s*['"]0000-00-00['"]\)\s*=\s*['"]0000-00-00['"]""", flags=re.IGNORECASE)
ZERO_DATE_EQ = re.compile(r"""(?:=|is)\s*['"]0000-00-00['"]""", flags=re.IGNORECASE)
ZERO_DATE_NE = re.compile(r"""(?:!=|<>|is not)\s*['"]0000-00-00['"]""", flags=re.IGNORECASE)''',
        "Frappe: postgres database.py patterns definition"
    )
    patch_file(
        pg_db_postgres_py,
        """\tquery = convert_backtick_identifiers(str(query))
\tquery = replace_locate_with_strpos(query)
\t# select from requires \"\"""",
        """\tquery = convert_backtick_identifiers(str(query))
\tquery = replace_locate_with_strpos(query)
\tquery = INDEX_HINT_PATTERN.sub("", query)
\tquery = CURRENT_DATE_PATTERN.sub("CURRENT_DATE", query)
\tquery = ZERO_DATE_IFNULL_NE.sub(r"\\1 IS NOT NULL", query)
\tquery = ZERO_DATE_IFNULL_EQ.sub(r"\\1 IS NULL", query)
\tquery = ZERO_DATE_EQ.sub(" IS NULL", query)
\tquery = ZERO_DATE_NE.sub(" IS NOT NULL", query)
\t# select from requires \"\"""",
        "Frappe: postgres database.py query normalization in modify_query"
    )

    # ------------------------------------------------------------------
    # 1f. Patch Frappe: query_builder/custom.py GROUP_CONCAT to STRING_AGG
    # ------------------------------------------------------------------
    qb_custom_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/query_builder/custom.py")
    patch_file(
        qb_custom_py,
        """\tdef get_sql(self, **kwargs):
\t\t# SEPARATOR goes inside the closing paren, so render without the alias and re-attach it""",
        """\tdef get_sql(self, **kwargs):
\t\tif getattr(frappe.db, "db_type", None) == "postgres":
\t\t\tsep = frappe.db.escape(self._separator if self._separator is not None else ",")
\t\t\targs = [term.get_sql(**kwargs) for term in self.args]
\t\t\tdistinct = "DISTINCT " if self._distinct else ""
\t\t\tsql = f"STRING_AGG({distinct}{', '.join(args)}, {sep})"
\t\t\tif kwargs.get("with_alias") and self.alias:
\t\t\t\treturn format_alias_sql(sql, self.alias, **kwargs)
\t\t\treturn sql

\t\t# SEPARATOR goes inside the closing paren, so render without the alias and re-attach it""",
        "Frappe: query_builder GROUP_CONCAT STRING_AGG on PostgreSQL"
    )

    # ------------------------------------------------------------------
    # 2d. Patch ERPNext v16: update_company_custom_field_in_bin.py PostgreSQL UPDATE FROM
    # ------------------------------------------------------------------
    bin_patch_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/patches/v16_0/update_company_custom_field_in_bin.py"
    )
    patch_file(
        bin_patch_py,
        """\tfrappe.db.sql(
\t\t\"\"\"
        UPDATE `tabBin` b
        INNER JOIN `tabWarehouse` w ON b.warehouse = w.name
        SET b.company = w.company
        WHERE b.company IS NULL OR b.company = ''
    \"\"\"
\t)""",
        """\tif frappe.db.db_type == "postgres":
\t\tfrappe.db.sql(
\t\t\t\"\"\"
        UPDATE `tabBin` b
        SET company = w.company
        FROM `tabWarehouse` w
        WHERE b.warehouse = w.name
        AND (b.company IS NULL OR b.company = '')
    \"\"\"
\t\t)
\telse:
\t\tfrappe.db.sql(
\t\t\t\"\"\"
        UPDATE `tabBin` b
        INNER JOIN `tabWarehouse` w ON b.warehouse = w.name
        SET b.company = w.company
        WHERE b.company IS NULL OR b.company = ''
    \"\"\"
\t\t)""",
        "ERPNext v16: update_company_custom_field_in_bin PostgreSQL UPDATE FROM syntax"
    )

    # ------------------------------------------------------------------
    # 2e. Patch ERPNext v16: set_outstanding_for_zero_portion_payment_terms.py
    # ------------------------------------------------------------------
    zero_portion_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/patches/v16_0/set_outstanding_for_zero_portion_payment_terms.py"
    )
    patch_file(
        zero_portion_py,
        """\t\t(
\t\t\tfrappe.qb.update(ps)
\t\t\t.join(parent)
\t\t\t.on(ps.parent == parent.name)
\t\t\t.set(ps.outstanding, outstanding)
\t\t\t.set(ps.base_payment_amount, ps.payment_amount * parent.conversion_rate)
\t\t\t.set(ps.base_outstanding, outstanding * parent.conversion_rate)
\t\t\t.where(
\t\t\t\t(ps.parenttype == parenttype)
\t\t\t\t& (parent.docstatus == 1)
\t\t\t\t& (ps.invoice_portion == 0)
\t\t\t\t& (ps.outstanding == 0)
\t\t\t\t& (settled < ps.payment_amount)
\t\t\t)
\t\t).run()""",
        """\t\tif frappe.db.db_type == "postgres":
\t\t\tfrappe.db.sql(
\t\t\t\tf'''
\t\t\t\tUPDATE "tabPayment Schedule" ps
\t\t\t\tSET "outstanding" = ps."payment_amount" - (ps."paid_amount" + ps."discounted_amount"),
\t\t\t\t    "base_payment_amount" = ps."payment_amount" * p."conversion_rate",
\t\t\t\t    "base_outstanding" = (ps."payment_amount" - (ps."paid_amount" + ps."discounted_amount")) * p."conversion_rate"
\t\t\t\tFROM "tab{parenttype}" p
\t\t\t\tWHERE ps."parent" = p."name"
\t\t\t\t  AND ps."parenttype" = %s
\t\t\t\t  AND p."docstatus" = 1
\t\t\t\t  AND ps."invoice_portion" = 0
\t\t\t\t  AND ps."outstanding" = 0
\t\t\t\t  AND (ps."paid_amount" + ps."discounted_amount") < ps."payment_amount"
\t\t\t\t''',
\t\t\t\t(parenttype,),
\t\t\t)
\t\telse:
\t\t\t(
\t\t\t\tfrappe.qb.update(ps)
\t\t\t\t.join(parent)
\t\t\t\t.on(ps.parent == parent.name)
\t\t\t\t.set(ps.outstanding, outstanding)
\t\t\t\t.set(ps.base_payment_amount, ps.payment_amount * parent.conversion_rate)
\t\t\t\t.set(ps.base_outstanding, outstanding * parent.conversion_rate)
\t\t\t\t.where(
\t\t\t\t\t(ps.parenttype == parenttype)
\t\t\t\t\t& (parent.docstatus == 1)
\t\t\t\t\t& (ps.invoice_portion == 0)
\t\t\t\t\t& (ps.outstanding == 0)
\t\t\t\t\t& (settled < ps.payment_amount)
\t\t\t\t)
\t\t\t).run()""",
        "ERPNext v16: set_outstanding_for_zero_portion_payment_terms UPDATE FROM syntax"
    )

    # ------------------------------------------------------------------
    # 2f. Patch ERPNext v16: update_serial_no_reference_name.py
    # ------------------------------------------------------------------
    serial_ref_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/patches/v16_0/update_serial_no_reference_name.py"
    )
    patch_file(
        serial_ref_py,
        """\tquery = (
\t\tfrappe.qb.update(serial_no)
\t\t.join(sabb_entry)
\t\t.on(sabb_entry.serial_no == serial_no.name)
\t\t.join(sabb)
\t\t.on(sabb.name == sabb_entry.parent)
\t\t.set(serial_no.reference_name, serial_no.purchase_document_no)
\t\t.set(serial_no.reference_doctype, sabb.voucher_type)
\t\t.set(serial_no.posting_date, sabb.posting_date)
\t\t.where(
\t\t\t(sabb.voucher_no == serial_no.purchase_document_no)
\t\t\t& (sabb.is_cancelled == 0)
\t\t\t& (sabb_entry.docstatus == 1)
\t\t)
\t)

\tquery.run()""",
        """\tif frappe.db.db_type == "postgres":
\t\tfrappe.db.sql(
\t\t\t\"\"\"
\t\t\tUPDATE "tabSerial No" sn
\t\t\tSET reference_name = sn.purchase_document_no,
\t\t\t    reference_doctype = sabb.voucher_type,
\t\t\t    posting_date = sabb.posting_date
\t\t\tFROM "tabSerial and Batch Entry" sabb_entry, "tabSerial and Batch Bundle" sabb
\t\t\tWHERE sabb_entry.serial_no = sn.name
\t\t\t  AND sabb.name = sabb_entry.parent
\t\t\t  AND sabb.voucher_no = sn.purchase_document_no
\t\t\t  AND sabb.is_cancelled = 0
\t\t\t  AND sabb_entry.docstatus = 1
\t\t\t\"\"\"
\t\t)
\telse:
\t\tquery = (
\t\t\tfrappe.qb.update(serial_no)
\t\t\t.join(sabb_entry)
\t\t\t.on(sabb_entry.serial_no == serial_no.name)
\t\t\t.join(sabb)
\t\t.on(sabb.name == sabb_entry.parent)
\t\t\t.set(serial_no.reference_name, serial_no.purchase_document_no)
\t\t\t.set(serial_no.reference_doctype, sabb.voucher_type)
\t\t\t.set(serial_no.posting_date, sabb.posting_date)
\t\t\t.where(
\t\t\t\t(sabb.voucher_no == serial_no.purchase_document_no)
\t\t\t\t& (sabb.is_cancelled == 0)
\t\t\t\t& (sabb_entry.docstatus == 1)
\t\t\t)
\t\t)
\t\tquery.run()""",
        "ERPNext v16: update_serial_no_reference_name UPDATE FROM syntax"
    )

    # ------------------------------------------------------------------
    # 2g. Patch ERPNext v16: set_posting_datetime_for_sabb_and_drop_indexes.py
    # ------------------------------------------------------------------
    sabb_patch_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/patches/v16_0/set_posting_datetime_for_sabb_and_drop_indexes.py"
    )
    patch_file(
        sabb_patch_py,
        """def set_posting_datetime(names):
\tsabb = frappe.qb.DocType("Serial and Batch Bundle").as_("sabb")
\tsle = frappe.qb.DocType("Stock Ledger Entry")

\t(
\t\tfrappe.qb.update(sabb)
\t\t.join(sle)
\t\t.on(sabb.name == sle.serial_and_batch_bundle)
\t\t.set(sabb.posting_datetime, sle.posting_datetime)
\t\t.where((sle.is_cancelled == 0) & sabb.name.isin(names))
\t).run()""",
        """def set_posting_datetime(names):
\tif frappe.db.db_type == "postgres":
\t\tfrappe.db.sql(
\t\t\t\"\"\"
\t\t\tUPDATE "tabSerial and Batch Bundle" sabb
\t\t\tSET posting_datetime = sle.posting_datetime
\t\t\tFROM "tabStock Ledger Entry" sle
\t\t\tWHERE sabb.name = sle.serial_and_batch_bundle
\t\t\t  AND sle.is_cancelled = 0
\t\t\t  AND sabb.name = ANY(%s)
\t\t\t\"\"\",
\t\t\t(list(names),),
\t\t)
\telse:
\t\tsabb = frappe.qb.DocType("Serial and Batch Bundle").as_("sabb")
\t\tsle = frappe.qb.DocType("Stock Ledger Entry")
\t\t(
\t\t\tfrappe.qb.update(sabb)
\t\t\t.join(sle)
\t\t\t.on(sabb.name == sle.serial_and_batch_bundle)
\t\t\t.set(sabb.posting_datetime, sle.posting_datetime)
\t\t\t.where((sle.is_cancelled == 0) & sabb.name.isin(names))
\t\t).run()""",
        "ERPNext v16: set_posting_datetime UPDATE FROM syntax"
    )
    patch_file(
        sabb_patch_py,
        """\t\ttry:
\t\t\tfrappe.db.sql_ddl(f"ALTER TABLE `{table}` DROP INDEX `{index}`")
\t\t\tclick.echo(f"✓ dropped {index} index from {table}")
\t\texcept Exception:
\t\t\tfrappe.log_error("Failed to drop index")""",
        """\t\ttry:
\t\t\tif frappe.db.db_type == "postgres":
\t\t\t\tfrappe.db.sql_ddl(f'DROP INDEX IF EXISTS "{index}"')
\t\t\telse:
\t\t\t\tfrappe.db.sql_ddl(f"ALTER TABLE `{table}` DROP INDEX `{index}`")
\t\t\tclick.echo(f"✓ dropped {index} index from {table}")
\t\texcept Exception:
\t\t\tif frappe.db.db_type == "postgres":
\t\t\t\tfrappe.db.rollback()
\t\t\tfrappe.log_error("Failed to drop index")""",
        "ERPNext v16: drop sabb indexes PostgreSQL DROP INDEX syntax"
    )
    drop_sle_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/patches/v15_0/drop_sle_indexes.py"
    )
    patch_file(
        drop_sle_py,
        """\t\ttry:
\t\t\tfrappe.db.sql_ddl(f"ALTER TABLE `{table}` DROP INDEX `{index}`")
\t\t\tclick.echo(f"✓ dropped {index} index from {table}")
\t\texcept Exception:
\t\t\tfrappe.log_error("Failed to drop index")""",
        """\t\ttry:
\t\t\tif frappe.db.db_type == "postgres":
\t\t\t\tfrappe.db.sql_ddl(f'DROP INDEX IF EXISTS "{index}"')
\t\t\telse:
\t\t\t\tfrappe.db.sql_ddl(f"ALTER TABLE `{table}` DROP INDEX `{index}`")
\t\t\tclick.echo(f"✓ dropped {index} index from {table}")
\t\texcept Exception:
\t\t\tif frappe.db.db_type == "postgres":
\t\t\t\tfrappe.db.rollback()
\t\t\tfrappe.log_error("Failed to drop index")""",
        "ERPNext: drop_sle_indexes PostgreSQL DROP INDEX syntax"
    )
    closing_stock_patch_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/patches/v15_0/refactor_closing_stock_balance.py"
    )
    patch_file(
        closing_stock_patch_py,
        """\t\tgroup_by="company",
\t\torder_by="creation desc",""",
        """\t\tgroup_by="company, status, from_date, to_date",
\t\torder_by=None,""",
        "ERPNext: refactor_closing_stock_balance full GROUP BY"
    )
    inv_dim_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/doctype/inventory_dimension/inventory_dimension.py")
    patch_file(
        inv_dim_py,
        """\t\tdimensions = frappe.get_all(
\t\t\t"Inventory Dimension",
\t\t\tfields=[
\t\t\t\t"distinct target_fieldname as fieldname",
\t\t\t\t"source_fieldname",
\t\t\t\t"reference_document as doctype",
\t\t\t\t"validate_negative_stock",
\t\t\t],
\t\t)""",
        """\t\tdimensions = frappe.get_all(
\t\t\t"Inventory Dimension",
\t\t\tfields=[
\t\t\t\t"distinct target_fieldname as fieldname",
\t\t\t\t"source_fieldname",
\t\t\t\t"reference_document as doctype",
\t\t\t\t"validate_negative_stock",
\t\t\t],
\t\t\torder_by=None,
\t\t)""",
        "ERPNext: inventory_dimension DISTINCT query order_by removal (v15)"
    )
    patch_file(
        inv_dim_py,
        """\t\torder_by="creation",
\t\tdistinct=True,""",
        """\t\torder_by=None,
\t\tdistinct=True,""",
        "ERPNext: inventory_dimension DISTINCT order_by removal (v16)"
    )

    # ------------------------------------------------------------------
    # 2h. Patch ERPNext: financial_statements.py force_index MariaDB guard
    # ------------------------------------------------------------------
    fin_statements_py = os.path.join(
        BENCH_DIR, "apps/erpnext/erpnext/accounts/report/financial_statements.py"
    )
    patch_file(
        fin_statements_py,
        """\t\tquery = query.where(gl_entry.is_cancelled == 0)
\t\tquery = query.where(gl_entry.posting_date <= to_date)
\t\tquery = query.force_index("posting_date_company_index")""",
        """\t\tquery = query.where(gl_entry.is_cancelled == 0)
\t\tquery = query.where(gl_entry.posting_date <= to_date)
\t\tif frappe.db.db_type == "mariadb":
\t\t\tquery = query.force_index("posting_date_company_index")""",
        "ERPNext: financial_statements.py force_index MariaDB check"
    )

    # ------------------------------------------------------------------
    # 3. Patch ERPNext: accounts/utils.py Payment Ledger CTE GROUP BY
    # ------------------------------------------------------------------
    accounts_utils_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/utils.py")
    patch_file(
        accounts_utils_py,
        "from frappe.query_builder.functions import Count, IfNull, Max, Round, Sum",
        "from frappe.query_builder.functions import Count, IfNull, Max, Min, Round, Sum",
        "ERPNext: accounts/utils.py Min function import"
    )
    patch_file(
        accounts_utils_py,
        ".set(ple.delinked, True)",
        ".set(ple.delinked, 1)",
        "ERPNext: Payment Ledger delinked smallint 1 instead of boolean True"
    )
    patch_file(
        accounts_utils_py,
        """\t\t# build query for voucher amount
\t\tquery_voucher_amount = (
\t\t\tqb.from_(ple)
\t\t\t.select(
\t\t\t\tple.account,
\t\t\t\tple.voucher_type,
\t\t\t\tple.voucher_no,
\t\t\t\tple.party_type,
\t\t\t\tple.party,
\t\t\t\tple.posting_date,
\t\t\t\tple.due_date,
\t\t\t\tple.account_currency.as_("currency"),
\t\t\t\tple.cost_center.as_("cost_center"),
\t\t\t\tSum(ple.amount).as_("amount"),
\t\t\t\tSum(ple.amount_in_account_currency).as_("amount_in_account_currency"),
\t\t\t\tple.remarks,
\t\t\t)
\t\t\t.where(ple.delinked == 0)
\t\t\t.where(Criterion.all(filter_on_voucher_no))
\t\t\t.where(Criterion.all(self.common_filter))
\t\t\t.where(Criterion.all(self.dimensions_filter))
\t\t\t.where(Criterion.all(self.voucher_posting_date))
\t\t\t.groupby(ple.voucher_type, ple.voucher_no, ple.party_type, ple.party)
\t\t)""",
        """\t\t# build query for voucher amount
\t\tquery_voucher_amount = (
\t\t\tqb.from_(ple)
\t\t\t.select(
\t\t\t\tple.account,
\t\t\t\tple.voucher_type,
\t\t\t\tple.voucher_no,
\t\t\t\tple.party_type,
\t\t\t\tple.party,
\t\t\t\tMin(ple.posting_date).as_("posting_date"),
\t\t\t\tMin(ple.due_date).as_("due_date"),
\t\t\t\tple.account_currency.as_("currency"),
\t\t\t\tMax(ple.cost_center).as_("cost_center"),
\t\t\t\tSum(ple.amount).as_("amount"),
\t\t\t\tSum(ple.amount_in_account_currency).as_("amount_in_account_currency"),
\t\t\t\tMax(ple.remarks).as_("remarks"),
\t\t\t)
\t\t\t.where(ple.delinked == 0)
\t\t\t.where(Criterion.all(filter_on_voucher_no))
\t\t\t.where(Criterion.all(self.common_filter))
\t\t\t.where(Criterion.all(self.dimensions_filter))
\t\t\t.where(Criterion.all(self.voucher_posting_date))
\t\t\t.groupby(ple.account, ple.voucher_type, ple.voucher_no, ple.party_type, ple.party, ple.account_currency)
\t\t)""",
        "ERPNext: Payment Ledger query_voucher_amount full GROUP BY"
    )
    patch_file(
        accounts_utils_py,
        """\t\t# build query for voucher outstanding
\t\tquery_voucher_outstanding = (
\t\t\tqb.from_(ple)
\t\t\t.select(
\t\t\t\tple.account,
\t\t\t\tple.against_voucher_type.as_("voucher_type"),
\t\t\t\tple.against_voucher_no.as_("voucher_no"),
\t\t\t\tple.party_type,
\t\t\t\tple.party,
\t\t\t\tple.posting_date,
\t\t\t\tple.due_date,
\t\t\t\tple.account_currency.as_("currency"),
\t\t\t\tSum(ple.amount).as_("amount"),
\t\t\t\tSum(ple.amount_in_account_currency).as_("amount_in_account_currency"),
\t\t\t)
\t\t\t.where(ple.delinked == 0)
\t\t\t.where(Criterion.all(filter_on_against_voucher_no))
\t\t\t.where(Criterion.all(self.common_filter))
\t\t\t.groupby(ple.against_voucher_type, ple.against_voucher_no, ple.party_type, ple.party)
\t\t)""",
        """\t\t# build query for voucher outstanding
\t\tquery_voucher_outstanding = (
\t\t\tqb.from_(ple)
\t\t\t.select(
\t\t\t\tple.account,
\t\t\t\tple.against_voucher_type.as_("voucher_type"),
\t\t\t\tple.against_voucher_no.as_("voucher_no"),
\t\t\t\tple.party_type,
\t\t\t\tple.party,
\t\t\t\tMin(ple.posting_date).as_("posting_date"),
\t\t\t\tMin(ple.due_date).as_("due_date"),
\t\t\t\tple.account_currency.as_("currency"),
\t\t\t\tSum(ple.amount).as_("amount"),
\t\t\t\tSum(ple.amount_in_account_currency).as_("amount_in_account_currency"),
\t\t\t)
\t\t\t.where(ple.delinked == 0)
\t\t\t.where(Criterion.all(filter_on_against_voucher_no))
\t\t\t.where(Criterion.all(self.common_filter))
\t\t\t.groupby(ple.account, ple.against_voucher_type, ple.against_voucher_no, ple.party_type, ple.party, ple.account_currency)
\t\t)""",
        "ERPNext: Payment Ledger query_voucher_outstanding full GROUP BY"
    )
    patch_file(
        accounts_utils_py,
        """\t\t# build CTE filter
\t\t# only fetch invoices
\t\tif self.get_invoices:
\t\t\tself.cte_query_voucher_amount_and_outstanding = (
\t\t\t\tself.cte_query_voucher_amount_and_outstanding.having(
\t\t\t\t\tqb.Field("outstanding_in_account_currency") > 0
\t\t\t\t)
\t\t\t)
\t\t# only fetch payments
\t\telif self.get_payments:
\t\t\tself.cte_query_voucher_amount_and_outstanding = (
\t\t\t\tself.cte_query_voucher_amount_and_outstanding.having(
\t\t\t\t\tqb.Field("outstanding_in_account_currency") < 0
\t\t\t\t)
\t\t\t)""",
        """\t\t# build CTE filter
\t\t# only fetch invoices
\t\tif self.get_invoices:
\t\t\tself.cte_query_voucher_amount_and_outstanding = (
\t\t\t\tself.cte_query_voucher_amount_and_outstanding.where(
\t\t\t\t\tTable("outstanding").amount_in_account_currency > 0
\t\t\t\t)
\t\t\t)
\t\t# only fetch payments
\t\telif self.get_payments:
\t\t\tself.cte_query_voucher_amount_and_outstanding = (
\t\t\t\tself.cte_query_voucher_amount_and_outstanding.where(
\t\t\t\t\tTable("outstanding").amount_in_account_currency < 0
\t\t\t\t)
\t\t\t)""",
        "ERPNext: Payment Ledger CTE query HAVING to WHERE on column"
    )

    # ------------------------------------------------------------------
    # 4. Patch ERPNext: payment_entry.py string literals and GROUP BY
    # ------------------------------------------------------------------
    payment_entry_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/doctype/payment_entry/payment_entry.py")
    patch_file(
        payment_entry_py,
        '"{voucher_type}" as voucher_type',
        "'{voucher_type}' as voucher_type",
        "ERPNext: Payment Entry voucher_type single-quoted literal"
    )
    patch_file(
        payment_entry_py,
        'and status != "Closed"',
        "and status != 'Closed'",
        "ERPNext: Payment Entry status != 'Closed' single-quoted literal"
    )
    patch_file(
        payment_entry_py,
        'from frappe.query_builder.functions import Count',
        'from frappe.query_builder.functions import Count, Max',
        "ERPNext: Payment Entry Max function import"
    )
    patch_file(
        payment_entry_py,
        'PR.name.as_("payment_request"),',
        'Max(PR.name).as_("payment_request"),',
        "ERPNext: Payment Entry subquery Max(PR.name) aggregation"
    )

    # ------------------------------------------------------------------
    # 5. Patch ERPNext Reports & Queries for PostgreSQL Full GROUP BY & Dialect
    # ------------------------------------------------------------------
    # 5a. Trial Balance: full GROUP BY with account_currency
    trial_balance_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/report/trial_balance/trial_balance.py")
    patch_file(
        trial_balance_py,
        """.where((closing_balance.company == filters.company) & (closing_balance.account.isin(accounts)))
\t\t.groupby(closing_balance.account)""",
        """.where((closing_balance.company == filters.company) & (closing_balance.account.isin(accounts)))
\t\t.groupby(closing_balance.account, closing_balance.account_currency)""",
        "ERPNext: Trial Balance get_opening_balance full GROUP BY"
    )

    # 5b. Financial Statements: get_accounting_entries GROUP BY and unaggregated columns
    patch_file(
        fin_statements_py,
        """\tif doctype == "GL Entry":
\t\tquery = query.select(gl_entry.posting_date, gl_entry.is_opening, gl_entry.fiscal_year)
\t\tquery = query.where(gl_entry.is_cancelled == 0)
\t\tquery = query.where(gl_entry.posting_date <= to_date)
\t\tif frappe.db.db_type == "mariadb":
\t\t\tquery = query.force_index("posting_date_company_index")

\t\tif ignore_opening_entries and not ignore_is_opening:
\t\t\tquery = query.where(gl_entry.is_opening == "No")
\telse:
\t\tquery = query.select(gl_entry.closing_date.as_("posting_date"))
\t\tquery = query.where(gl_entry.period_closing_voucher == period_closing_voucher)

\tquery = apply_additional_conditions(doctype, query, from_date, ignore_closing_entries, filters)

\tif (root_lft and root_rgt) or root_type:
\t\taccount_filter_query = get_account_filter_query(root_lft, root_rgt, root_type, gl_entry)
\t\tquery = query.where(ExistsCriterion(account_filter_query))

\tif group_by_account:
\t\tquery = query.groupby("account")""",
        """\tif doctype == "GL Entry":
\t\tif not group_by_account:
\t\t\tquery = query.select(gl_entry.posting_date, gl_entry.is_opening, gl_entry.fiscal_year)
\t\tquery = query.where(gl_entry.is_cancelled == 0)
\t\tquery = query.where(gl_entry.posting_date <= to_date)
\t\tif frappe.db.db_type == "mariadb":
\t\t\tquery = query.force_index("posting_date_company_index")

\t\tif ignore_opening_entries and not ignore_is_opening:
\t\t\tquery = query.where(gl_entry.is_opening == "No")
\telse:
\t\tif not group_by_account:
\t\t\tquery = query.select(gl_entry.closing_date.as_("posting_date"))
\t\tquery = query.where(gl_entry.period_closing_voucher == period_closing_voucher)

\tquery = apply_additional_conditions(doctype, query, from_date, ignore_closing_entries, filters)

\tif (root_lft and root_rgt) or root_type:
\t\taccount_filter_query = get_account_filter_query(root_lft, root_rgt, root_type, gl_entry)
\t\tquery = query.where(ExistsCriterion(account_filter_query))

\tif group_by_account:
\t\tquery = query.groupby(gl_entry.account, gl_entry.account_currency)""",
        "ERPNext: financial_statements.py get_accounting_entries full GROUP BY"
    )

    # 5c. Purchase Register: single-quoted 'Add' literal
    purchase_reg_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/report/purchase_register/purchase_register.py")
    patch_file(
        purchase_reg_py,
        """select parent, account_head, case add_deduct_tax when "Add" then sum(base_tax_amount_after_discount_amount)""",
        """select parent, account_head, case add_deduct_tax when 'Add' then sum(base_tax_amount_after_discount_amount)""",
        "ERPNext: Purchase Register 'Add' single-quoted string literal"
    )

    # 5d. Daily Timesheet Summary: timestamp casting for PostgreSQL
    daily_ts_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/projects/report/daily_timesheet_summary/daily_timesheet_summary.py")
    patch_file(
        daily_ts_py,
        """def get_conditions(filters):
\tconditions = "`tabTimesheet`.docstatus = 1"
\tif filters.get("from_date"):
\t\tconditions += " and `tabTimesheet Detail`.from_time >= timestamp(%(from_date)s, %(from_time)s)"
\tif filters.get("to_date"):
\t\tconditions += " and `tabTimesheet Detail`.from_time < timestamp(%(to_date)s, %(to_time)s)\"""",
        """def get_conditions(filters):
\tconditions = "`tabTimesheet`.docstatus = 1"
\tif frappe.db.db_type == "postgres":
\t\tif filters.get("from_date"):
\t\t\tconditions += " and `tabTimesheet Detail`.from_time >= (%(from_date)s || ' ' || %(from_time)s)::timestamp"
\t\tif filters.get("to_date"):
\t\t\tconditions += " and `tabTimesheet Detail`.from_time < (%(to_date)s || ' ' || %(to_time)s)::timestamp"
\telse:
\t\tif filters.get("from_date"):
\t\t\tconditions += " and `tabTimesheet Detail`.from_time >= timestamp(%(from_date)s, %(from_time)s)"
\t\tif filters.get("to_date"):
\t\t\tconditions += " and `tabTimesheet Detail`.from_time < timestamp(%(to_date)s, %(to_time)s)\"""",
        "ERPNext: Daily Timesheet Summary timestamp casting on PostgreSQL"
    )

    # 5e. Payment Terms Status for Sales Order: filters dict and GROUP BY
    pts_so_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/selling/report/payment_terms_status_for_sales_order/payment_terms_status_for_sales_order.py")
    patch_file(
        pts_so_py,
        """def execute(filters=None):
\tcolumns = get_columns()""",
        """def execute(filters=None):
\tfilters = frappe._dict(filters or {})
\tcolumns = get_columns()""",
        "ERPNext: Payment Terms Status for Sales Order filters dict"
    )
    patch_file(
        pts_so_py,
        """.where((sii.sales_order.isin([x.name for x in sorders])) & (si.docstatus == 1))
\t\t\t.groupby(sii.parent)""",
        """.where((sii.sales_order.isin([x.name for x in sorders])) & (si.docstatus == 1))
\t\t\t.groupby(sii.parent, sii.sales_order, si.base_grand_total)""",
        "ERPNext: Payment Terms Status for Sales Order full GROUP BY"
    )

    # 5f. Sales Payment Summary: subquery GROUP BY columns
    sps_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/report/sales_payment_summary/sales_payment_summary.py")
    patch_file(
        sps_py,
        """group by a.owner, a.posting_date, mode_of_payment""",
        """group by a.owner, a.posting_date, b.mode_of_payment""",
        "ERPNext: Sales Payment Summary a.owner group by"
    )
    patch_file(
        sps_py,
        """group by si.owner, si.posting_date, mode_of_payment""",
        """group by si.owner, si.posting_date, a.voucher_type""",
        "ERPNext: Sales Payment Summary si.owner group by"
    )

    # 5g. Total Stock Summary: full GROUP BY with item.description
    total_stock_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/total_stock_summary/total_stock_summary.py")
    patch_file(
        total_stock_py,
        """\tquery = query.select(item.item_code, item.description, Sum(bin.actual_qty).as_("actual_qty")).groupby(
\t\titem.item_code
\t)""",
        """\tquery = query.select(item.item_code, item.description, Sum(bin.actual_qty).as_("actual_qty")).groupby(
\t\titem.item_code, item.description
\t)""",
        "ERPNext: Total Stock Summary full GROUP BY"
    )

    # 5h. Batch-Wise Balance History: full GROUP BY
    batch_history_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/batch_wise_balance_history/batch_wise_balance_history.py")
    patch_file(
        batch_history_py,
        """.groupby(sle.voucher_no, sle.batch_no, sle.item_code, sle.warehouse)""",
        """.groupby(sle.voucher_no, sle.batch_no, sle.item_code, sle.warehouse, sle.posting_date)""",
        "ERPNext: Batch-Wise Balance History query 1 full GROUP BY"
    )
    patch_file(
        batch_history_py,
        """.groupby(sle.voucher_no, batch_package.batch_no, batch_package.warehouse)""",
        """.groupby(sle.voucher_no, sle.item_code, sle.warehouse, batch_package.batch_no, batch_package.warehouse, sle.posting_date)""",
        "ERPNext: Batch-Wise Balance History query 2 full GROUP BY"
    )

    # 5i. BOM Stock Analysis: Min(bom_item.idx) and Max() aggregations
    bom_analysis_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/manufacturing/report/bom_stock_analysis/bom_stock_analysis.py")
    patch_file(
        bom_analysis_py,
        "from frappe.query_builder.functions import IfNull, Max, Sum",
        "from frappe.query_builder.functions import IfNull, Max, Min, Sum",
        "ERPNext: BOM Stock Analysis Min function import"
    )
    patch_file(
        bom_analysis_py,
        """\t\t.select(
\t\t\tbom_item.item_code,
\t\t\tbom_item.description,
\t\t\tbom_item.parent.as_("from_bom_no"),
\t\t\tSum(bom_item.stock_qty).as_("bom_stock_qty"),
\t\t\tIfNull(Max(stock_qty.actual_qty), 0).as_("actual_qty"),
\t\t)
\t\t.where((bom_item.parent == filters.get("bom")) & (bom_item.parenttype == "BOM"))
\t\t.groupby(bom_item.item_code)
\t\t.orderby(bom_item.idx)
\t)

\tif bom_item_table == "BOM Item":
\t\tquery = query.select(bom_item.bom_no, bom_item.is_phantom_item)""",
        """\t\t.select(
\t\t\tbom_item.item_code,
\t\t\tMax(bom_item.description).as_("description"),
\t\t\tMax(bom_item.parent).as_("from_bom_no"),
\t\t\tSum(bom_item.stock_qty).as_("bom_stock_qty"),
\t\t\tIfNull(Max(stock_qty.actual_qty), 0).as_("actual_qty"),
\t\t)
\t\t.where((bom_item.parent == filters.get("bom")) & (bom_item.parenttype == "BOM"))
\t\t.groupby(bom_item.item_code)
\t\t.orderby(Min(bom_item.idx))
\t)

\tif bom_item_table == "BOM Item":
\t\tquery = query.select(Max(bom_item.bom_no).as_("bom_no"), Max(bom_item.is_phantom_item).as_("is_phantom_item"))""",
        "ERPNext: BOM Stock Analysis full GROUP BY and Min idx"
    )

    # 5j. Serial and Batch Bundle: full GROUP BY
    sabb_doc_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/doctype/serial_and_batch_bundle/serial_and_batch_bundle.py")
    patch_file(
        sabb_doc_py,
        """\t\t.where(batch_table.disabled == 0)
\t\t.where(stock_ledger_entry.is_cancelled == 0)
\t\t.groupby(batch_ledger.batch_no, batch_ledger.warehouse)
\t)""",
        """\t\t.where(batch_table.disabled == 0)
\t\t.where(stock_ledger_entry.is_cancelled == 0)
\t\t.groupby(batch_ledger.batch_no, batch_ledger.warehouse, batch_table.expiry_date, batch_table.creation)
\t)""",
        "ERPNext: get_available_batches full GROUP BY"
    )
    patch_file(
        sabb_doc_py,
        """\t\t.where((stock_ledger_entry.is_cancelled == 0) & (stock_ledger_entry.batch_no.isnotnull()))
\t\t.groupby(stock_ledger_entry.batch_no, stock_ledger_entry.warehouse)
\t)""",
        """\t\t.where((stock_ledger_entry.is_cancelled == 0) & (stock_ledger_entry.batch_no.isnotnull()))
\t\t.groupby(
\t\t\tstock_ledger_entry.batch_no,
\t\t\tstock_ledger_entry.warehouse,
\t\t\tstock_ledger_entry.item_code,
\t\t\tbatch_table.expiry_date,
\t\t\tbatch_table.creation,
\t\t)
\t)""",
        "ERPNext: get_stock_ledgers_batches full GROUP BY"
    )

    # 5k. Available Batch Report: full GROUP BY
    avail_batch_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/available_batch_report/available_batch_report.py")
    patch_file(
        avail_batch_py,
        """.groupby(table.batch_no, table.item_code, table.warehouse)""",
        """.groupby(table.batch_no, table.item_code, table.warehouse, batch.expiry_date)""",
        "ERPNext: Available Batch Report query 1 full GROUP BY"
    )
    patch_file(
        avail_batch_py,
        """.groupby(ch_table.batch_no, table.item_code, ch_table.warehouse)""",
        """.groupby(ch_table.batch_no, table.item_code, table.warehouse, ch_table.warehouse, batch.expiry_date)""",
        "ERPNext: Available Batch Report query 2 full GROUP BY"
    )

    # 5l. Stock and Account Value Comparison: remove name and MIN posting_date
    stk_acc_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/stock_and_account_value_comparison/stock_and_account_value_comparison.py")
    patch_file(
        stk_acc_py,
        """\treturn frappe.get_all(
\t\t"Stock Ledger Entry",
\t\tfilters=filters,
\t\tfields=[
\t\t\t"name",
\t\t\t"voucher_type",
\t\t\t"voucher_no",
\t\t\t{"SUM": "stock_value_difference", "as": "stock_value"},
\t\t\t"posting_date",
\t\t\t"posting_time",
\t\t],
\t\tgroup_by="voucher_type, voucher_no",
\t\torder_by="posting_date ASC, posting_time ASC",
\t)""",
        """\treturn frappe.get_all(
\t\t"Stock Ledger Entry",
\t\tfilters=filters,
\t\tfields=[
\t\t\t"voucher_type",
\t\t\t"voucher_no",
\t\t\t{"SUM": "stock_value_difference", "as": "stock_value"},
\t\t\t{"MIN": "posting_date", "as": "posting_date"},
\t\t\t{"MIN": "posting_time", "as": "posting_time"},
\t\t],
\t\tgroup_by="voucher_type, voucher_no",
\t\torder_by="posting_date ASC, posting_time ASC",
\t)""",
        "ERPNext: Stock and Account Value Comparison get_sle_data full GROUP BY"
    )
    patch_file(
        stk_acc_py,
        """\tgl_entries = frappe.get_all(
\t\t"GL Entry",
\t\tfilters=filters,
\t\tfields=[
\t\t\t"name",
\t\t\t"voucher_type",
\t\t\t"voucher_no",
\t\t\t"posting_date",
\t\t\t{
\t\t\t\t"SUB": [{"SUM": "debit_in_account_currency"}, {"SUM": "credit_in_account_currency"}],
\t\t\t\t"as": "account_value",
\t\t\t},
\t\t],
\t\tgroup_by="voucher_type, voucher_no",
\t)""",
        """\tgl_entries = frappe.get_all(
\t\t"GL Entry",
\t\tfilters=filters,
\t\tfields=[
\t\t\t"voucher_type",
\t\t\t"voucher_no",
\t\t\t{"MIN": "posting_date", "as": "posting_date"},
\t\t\t{
\t\t\t\t"SUB": [{"SUM": "debit_in_account_currency"}, {"SUM": "credit_in_account_currency"}],
\t\t\t\t"as": "account_value",
\t\t\t},
\t\t],
\t\tgroup_by="voucher_type, voucher_no",
\t)""",
        "ERPNext: Stock and Account Value Comparison get_gl_data full GROUP BY"
    )

    # 5m. Process Loss Report: full GROUP BY
    proc_loss_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/manufacturing/report/process_loss_report/process_loss_report.py")
    patch_file(
        proc_loss_py,
        """.groupby(se.work_order)
\t\t.having(Sum(se.process_loss_qty) > 0)""",
        """.groupby(se.work_order, wo.name, wo.status, wo.production_item, wo.qty)
\t\t.having(Sum(se.process_loss_qty) > 0)""",
        "ERPNext: Process Loss Report full GROUP BY"
    )

    # 5n. Requested Items to Order and Receive: full GROUP BY
    req_items_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/buying/report/requested_items_to_order_and_receive/requested_items_to_order_and_receive.py")
    patch_file(
        req_items_py,
        """\tquery = query.groupby(mr.name, mr_item.item_code).orderby(mr.transaction_date, mr.schedule_date)""",
        """\tquery = query.groupby(
\t\tmr.name,
\t\tmr.transaction_date,
\t\tmr_item.schedule_date,
\t\tmr_item.item_code,
\t\tmr_item.uom,
\t\tmr_item.stock_uom,
\t\tmr_item.item_name,
\t\tmr_item.description,
\t\tmr.company,
\t\tmr.schedule_date,
\t).orderby(mr.transaction_date, mr.schedule_date)""",
        "ERPNext: Requested Items to Order and Receive full GROUP BY"
    )

    # 5o. Incorrect Serial and Batch Bundle: valid filter fields
    inc_sabb_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/incorrect_serial_and_batch_bundle/incorrect_serial_and_batch_bundle.py")
    patch_file(
        inc_sabb_py,
        """\tfor field in filters:
\t\tquery = query.where(SABB[field] == filters[field])""",
        """\tfor field in ["item_code", "warehouse", "company", "voucher_type", "voucher_no"]:
\t\tif filters and filters.get(field):
\t\t\tquery = query.where(SABB[field] == filters[field])""",
        "ERPNext: Incorrect Serial and Batch Bundle filter valid fields"
    )

    # 5p. Stock Projected Qty: MariaDB 0000-00-00 zero date guard
    stk_proj_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/stock_projected_qty/stock_projected_qty.py")
    patch_file(
        stk_proj_py,
        """\t\t\t& (
\t\t\t\t(item.end_of_life > today())
\t\t\t\t| (item.end_of_life.isnull())
\t\t\t\t| (item.end_of_life == "0000-00-00")
\t\t\t)""",
        """\t\t\t& (
\t\t\t\t(item.end_of_life > today())
\t\t\t\t| (item.end_of_life.isnull())
\t\t\t\t| ((item.end_of_life == "0000-00-00") if frappe.db.db_type == "mariadb" else item.end_of_life.isnull())
\t\t\t)""",
        "ERPNext: Stock Projected Qty zero date guard"
    )

    # 5q. Reorder Item: MariaDB 0000-00-00 zero date guard
    reorder_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/reorder_item.py")
    patch_file(
        reorder_py,
        """\t\t\t& (
\t\t\t\t(item_table.end_of_life.isnull())
\t\t\t\t| (item_table.end_of_life > nowdate())
\t\t\t\t| (item_table.end_of_life == "0000-00-00")
\t\t\t)""",
        """\t\t\t& (
\t\t\t\t(item_table.end_of_life.isnull())
\t\t\t\t| (item_table.end_of_life > nowdate())
\t\t\t\t| ((item_table.end_of_life == "0000-00-00") if frappe.db.db_type == "mariadb" else item_table.end_of_life.isnull())
\t\t\t)""",
        "ERPNext: reorder_item zero date guard"
    )

    # 5r. Bank Clearance: MariaDB 0000-00-00 zero date guard
    bank_clr_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/doctype/bank_clearance/bank_clearance.py")
    patch_file(
        bank_clr_py,
        """(journal_entry.clearance_date.isnull()) | (journal_entry.clearance_date == "0000-00-00")""",
        """(journal_entry.clearance_date.isnull()) | ((journal_entry.clearance_date == "0000-00-00") if frappe.db.db_type == "mariadb" else journal_entry.clearance_date.isnull())""",
        "ERPNext: bank_clearance journal_entry clearance_date zero date guard"
    )
    patch_file(
        bank_clr_py,
        """(pe.clearance_date.isnull()) | (pe.clearance_date == "0000-00-00")""",
        """(pe.clearance_date.isnull()) | ((pe.clearance_date == "0000-00-00") if frappe.db.db_type == "mariadb" else pe.clearance_date.isnull())""",
        "ERPNext: bank_clearance pe clearance_date zero date guard"
    )
    patch_file(
        bank_clr_py,
        """(pi.clearance_date.isnull()) | (pi.clearance_date == "0000-00-00")""",
        """(pi.clearance_date.isnull()) | ((pi.clearance_date == "0000-00-00") if frappe.db.db_type == "mariadb" else pi.clearance_date.isnull())""",
        "ERPNext: bank_clearance pi clearance_date zero date guard"
    )
    patch_file(
        bank_clr_py,
        """(si_payment.clearance_date.isnull()) | (si_payment.clearance_date == "0000-00-00")""",
        """(si_payment.clearance_date.isnull()) | ((si_payment.clearance_date == "0000-00-00") if frappe.db.db_type == "mariadb" else si_payment.clearance_date.isnull())""",
        "ERPNext: bank_clearance si_payment clearance_date zero date guard"
    )

    # ------------------------------------------------------------------
    # 6. Frappe HR & Payroll (HRMS) PostgreSQL Compatibility Patches
    # ------------------------------------------------------------------
    # 6a. Employee Advance post-install patch: numeric where clause
    hrms_advance_patch_py = os.path.join(BENCH_DIR, "apps/hrms/hrms/patches/post_install/update_employee_advance_status.py")
    patch_file(
        hrms_advance_patch_py,
        """\t\t.where(
\t\t\t(advance.docstatus == 1)
\t\t\t& ((advance.return_amount) & (advance.paid_amount == advance.return_amount))
\t\t\t& (advance.status == "Paid")
\t\t)
\t).run()

\t(
\t\tfrappe.qb.update(advance)
\t\t.set(advance.status, "Partly Claimed and Returned")
\t\t.where(
\t\t\t(advance.docstatus == 1)
\t\t\t& (
\t\t\t\t(advance.claimed_amount & advance.return_amount)
\t\t\t\t& (advance.paid_amount == (advance.return_amount + advance.claimed_amount))
\t\t\t)
\t\t\t& (advance.status == "Paid")
\t\t)
\t).run()""",
        """\t\t.where(
\t\t\t(advance.docstatus == 1)
\t\t\t& (advance.return_amount > 0)
\t\t\t& (advance.paid_amount == advance.return_amount)
\t\t\t& (advance.status == "Paid")
\t\t)
\t).run()

\t(
\t\tfrappe.qb.update(advance)
\t\t.set(advance.status, "Partly Claimed and Returned")
\t\t.where(
\t\t\t(advance.docstatus == 1)
\t\t\t& (advance.claimed_amount > 0)
\t\t\t& (advance.return_amount > 0)
\t\t\t& (advance.paid_amount == (advance.return_amount + advance.claimed_amount))
\t\t\t& (advance.status == "Paid")
\t\t)
\t).run()""",
        "HRMS: update_employee_advance_status numeric boolean fix"
    )

    # 6b. Bank Remittance: Case-insensitive Company filter fix
    bank_remit_py = os.path.join(BENCH_DIR, "apps/hrms/hrms/payroll/report/bank_remittance/bank_remittance.py")
    patch_file(
        bank_remit_py,
        """("Company", "=", filters.company),""",
        """("company", "=", filters.company),""",
        "HRMS: bank_remittance case-sensitive column name fix"
    )

    # 6c. Shift Attendance: PostgreSQL Group By & Valid field filter fix
    shift_att_py = os.path.join(BENCH_DIR, "apps/hrms/hrms/hr/report/shift_attendance/shift_attendance.py")
    patch_file(
        shift_att_py,
        """\t\t.where(attendance.docstatus == 1)
\t\t.groupby(attendance.name)
\t)

\tfor field in filters:
\t\tif field == "from_date":
\t\t\tquery = query.where(attendance.attendance_date >= filters.from_date)
\t\telif field == "to_date":
\t\t\tquery = query.where(attendance.attendance_date <= filters.to_date)
\t\telif field in ["consider_grace_period", "include_attendance_without_checkins"]:
\t\t\tcontinue
\t\telif field == "employment_type":
\t\t\tif filters.employment_type:
\t\t\t\temployee = frappe.qb.DocType("Employee")
\t\t\t\tquery = (
\t\t\t\t\tquery.inner_join(employee)
\t\t\t\t\t.on(attendance.employee == employee.name)
\t\t\t\t\t.where(employee.employment_type == filters.employment_type)
\t\t\t\t)
\t\telse:
\t\t\tquery = query.where(attendance[field] == filters[field])""",
        """\t\t.where(attendance.docstatus == 1)
\t\t.distinct()
\t)

\tattendance_meta = frappe.get_meta("Attendance")
\tfor field in filters:
\t\tif field == "from_date":
\t\t\tquery = query.where(attendance.attendance_date >= filters.from_date)
\t\telif field == "to_date":
\t\t\tquery = query.where(attendance.attendance_date <= filters.to_date)
\t\telif field in ["consider_grace_period", "include_attendance_without_checkins"]:
\t\t\tcontinue
\t\telif field == "employment_type":
\t\t\tif filters.employment_type:
\t\t\t\temployee = frappe.qb.DocType("Employee")
\t\t\t\tquery = (
\t\t\t\t\tquery.inner_join(employee)
\t\t\t\t\t.on(attendance.employee == employee.name)
\t\t\t\t\t.where(employee.employment_type == filters.employment_type)
\t\t\t\t)
\t\telif attendance_meta.has_field(field):
\t\t\tquery = query.where(attendance[field] == filters[field])""",
        "HRMS: shift_attendance distinct and meta field check fix"
    )

    # ------------------------------------------------------------------
    # 57. Desk Apps Screen Customizations (System, Inventory, HR & Payroll, CRM)
    # ------------------------------------------------------------------
    frappe_hooks_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/hooks.py")
    patch_file(
        frappe_hooks_py,
        """add_to_apps_screen = [
\t{
\t\t"name": app_name,
\t\t"logo": app_logo_url,
\t\t"title": "Framework",
\t\t"route": app_home,
\t\t"has_permission": "frappe.permissions.check_app_permission",
\t\t# Sort order on the apps (desktop) screen; lower shows first. Framework is pinned last.
\t\t"sequence_id": 1000,
\t}
]""",
        """add_to_apps_screen = [
\t{
\t\t"name": app_name,
\t\t"logo": app_logo_url,
\t\t"title": "System",
\t\t"route": app_home,
\t\t"has_permission": "frappe.permissions.check_app_permission",
\t\t# Sort order on the apps (desktop) screen; lower shows first. Framework is pinned last.
\t\t"sequence_id": 1000,
\t}
]""",
        "Frappe hooks: rename Framework to System on apps screen"
    )

    erpnext_hooks_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/hooks.py")
    patch_file(
        erpnext_hooks_py,
        """add_to_apps_screen = [
\t{
\t\t"name": app_name,
\t\t"logo": "/assets/erpnext/images/erpnext-logo.svg",
\t\t"title": app_title,
\t\t"route": app_home,
\t\t"setup_wizard_text": "Let's give your business a home.",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 1,
\t}
]""",
        """add_to_apps_screen = [
\t{
\t\t"name": app_name,
\t\t"logo": "/assets/erpnext/images/erpnext-logo.svg",
\t\t"title": "Inventory",
\t\t"route": app_home,
\t\t"setup_wizard_text": "Let's give your business a home.",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 1,
\t},
\t{
\t\t"name": "accounting",
\t\t"logo": "/assets/erpnext/images/accounting-logo.svg",
\t\t"title": "Accounting",
\t\t"route": "/desk/accounting",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 2,
\t},
\t{
\t\t"name": "selling",
\t\t"logo": "/assets/erpnext/images/selling-logo.svg",
\t\t"title": "Selling",
\t\t"route": "/desk/selling",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 3,
\t},
\t{
\t\t"name": "buying",
\t\t"logo": "/assets/erpnext/images/buying-logo.svg",
\t\t"title": "Buying",
\t\t"route": "/desk/buying",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 4,
\t},
\t{
\t\t"name": "stock",
\t\t"logo": "/assets/erpnext/images/stock-logo.svg",
\t\t"title": "Stock",
\t\t"route": "/desk/stock",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 5,
\t},
\t{
\t\t"name": "manufacturing",
\t\t"logo": "/assets/erpnext/images/manufacturing-logo.svg",
\t\t"title": "Manufacturing",
\t\t"route": "/desk/manufacturing",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 6,
\t},
\t{
\t\t"name": "assets",
\t\t"logo": "/assets/erpnext/images/assets-logo.svg",
\t\t"title": "Assets",
\t\t"route": "/desk/assets",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 7,
\t},
\t{
\t\t"name": "projects",
\t\t"logo": "/assets/erpnext/images/projects-logo.svg",
\t\t"title": "Projects",
\t\t"route": "/desk/projects",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 8,
\t},
\t{
\t\t"name": "crm",
\t\t"logo": "/assets/erpnext/images/crm-logo.svg",
\t\t"title": "CRM",
\t\t"route": "/desk/crm",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 9,
\t},
\t{
\t\t"name": "task-management",
\t\t"logo": "/assets/erpnext/images/task-management-logo.svg",
\t\t"title": "Task Management",
\t\t"route": "/desk/task-management",
\t\t"has_permission": "erpnext.check_app_permission",
\t\t"sequence_id": 10,
\t},
]""",
        "ERPNext hooks: rename to Inventory and add CRM to apps screen"
    )

    hrms_hooks_py = os.path.join(BENCH_DIR, "apps/hrms/hrms/hooks.py")
    patch_file(
        hrms_hooks_py,
        """add_to_apps_screen = [
\t{
\t\t"name": "hrms",
\t\t"logo": "/assets/hrms/images/frappe-hr-logo.svg",
\t\t"title": "Frappe HR",
\t\t"route": app_home,
\t\t"setup_wizard_text": "Let's build a workplace your team will love.",
\t\t"has_permission": "hrms.hr.utils.check_app_permission",
\t\t"sequence_id": 2,
\t}
]""",
        """add_to_apps_screen = [
\t{
\t\t"name": "hrms",
\t\t"logo": "/assets/hrms/images/frappe-hr-logo.svg",
\t\t"title": "HR & Payroll",
\t\t"route": app_home,
\t\t"setup_wizard_text": "Let's build a workplace your team will love.",
\t\t"has_permission": "hrms.hr.utils.check_app_permission",
\t\t"sequence_id": 11,
\t},
\t{
\t\t"name": "recruitment",
\t\t"logo": "/assets/hrms/images/recruitment-logo.svg",
\t\t"title": "Recruitment",
\t\t"route": "/desk/recruitment",
\t\t"has_permission": "hrms.hr.utils.check_app_permission",
\t\t"sequence_id": 12,
\t},
\t{
\t\t"name": "performance",
\t\t"logo": "/assets/hrms/images/performance-logo.svg",
\t\t"title": "Performance",
\t\t"route": "/desk/performance",
\t\t"has_permission": "hrms.hr.utils.check_app_permission",
\t\t"sequence_id": 13,
\t},
\t{
\t\t"name": "payroll",
\t\t"logo": "/assets/hrms/images/payroll-logo.svg",
\t\t"title": "Payroll",
\t\t"route": "/desk/payroll",
\t\t"has_permission": "hrms.hr.utils.check_app_permission",
\t\t"sequence_id": 14,
\t},
\t{
\t\t"name": "expense",
\t\t"logo": "/assets/hrms/images/expenses-logo.svg",
\t\t"title": "Expense",
\t\t"route": "/desk/expenses",
\t\t"has_permission": "hrms.hr.utils.check_app_permission",
\t\t"sequence_id": 15,
\t},
]""",
        "HRMS hooks: rename Frappe HR to HR & Payroll"
    )

    frappe_apps_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/apps.py")
    patch_file(
        frappe_apps_py,
        """\t\tif app == "frappe":
\t\t\tcontinue
\t\tapp_details = frappe.get_hooks("add_to_apps_screen", app_name=app)
\t\tif not len(app_details):
\t\t\tcontinue
\t\tfor app_detail in app_details:
\t\t\ttry:
\t\t\t\thas_permission_path = app_detail.get("has_permission")
\t\t\t\tif has_permission_path and not frappe.get_attr(has_permission_path)():
\t\t\t\t\tcontinue
\t\t\t\tapp_list.append(
\t\t\t\t\t{
\t\t\t\t\t\t"name": app,""",
        """\t\t# if app == "frappe":
\t\t# \tcontinue
\t\tapp_details = frappe.get_hooks("add_to_apps_screen", app_name=app)
\t\tif not len(app_details):
\t\t\tcontinue
\t\tfor app_detail in app_details:
\t\t\ttry:
\t\t\t\thas_permission_path = app_detail.get("has_permission")
\t\t\t\tif has_permission_path and not frappe.get_attr(has_permission_path)():
\t\t\t\t\tcontinue
\t\t\t\tapp_list.append(
\t\t\t\t\t{
\t\t\t\t\t\t"name": app_detail.get("name") or app,""",
        "Frappe apps.py: support multi-entry apps and System in get_apps()"
    )

    frappe_boot_py = os.path.join(BENCH_DIR, "apps/frappe/frappe/boot.py")
    patch_file(
        frappe_boot_py,
        """		apps = frappe.get_hooks("add_to_apps_screen", app_name=app_name)
		app_info = {}""",
        """		apps = frappe.get_hooks("add_to_apps_screen", app_name=app_name)
		entries = apps if apps else [{}]
		for app_info in entries:""",
        "Frappe boot.py: iterate through all items in add_to_apps_screen"
    )

    stock_controller_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/controllers/stock_controller.py")
    patch_file(
        stock_controller_py,
        "from frappe.query_builder.functions import Count, Sum",
        "from frappe.query_builder.functions import Count, Max, Sum",
        "ERPNext stock_controller.py: import Max for PostgreSQL GROUP BY compatibility"
    )
    patch_file(
        stock_controller_py,
        ".select(Sum(lcv_item.applicable_charges), lcv_item.cost_center)",
        ".select(Sum(lcv_item.applicable_charges), Max(lcv_item.cost_center))",
        "ERPNext stock_controller.py: aggregate cost_center in set_landed_cost_voucher_amount"
    )

    budget_variance_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/accounts/report/budget_variance_report/budget_variance_report.py")
    patch_file(
        budget_variance_py,
        "\t\t.groupby(gle.name)\n\t\t.orderby(gle.fiscal_year)",
        "\t\t.groupby(gle.name, budget[budget_against])\n\t\t.orderby(gle.fiscal_year)",
        "ERPNext budget_variance_report.py: include budget[budget_against] in GROUP BY"
    )

    patch_file(
        os.path.join(BENCH_DIR, "apps/lending/lending/loan_management/report/past_cashflow_report/past_cashflow_report.py"),
        "\t\t.groupby(tlr.against_loan)\n\t\t.orderby(tlr.against_loan)",
        "\t\t.groupby(tlr.against_loan, tlr.applicant, tlr.loan_product)\n\t\t.orderby(tlr.against_loan)",
        "Lending past_cashflow_report.py: include applicant and loan_product in GROUP BY"
    )
    patch_file(
        os.path.join(BENCH_DIR, "apps/lending/lending/loan_management/report/alm_audit_report/alm_audit_report.py"),
        "\t\t.groupby(loan_demand.loan, loan_demand.demand_type, loan_demand.demand_subtype)",
        "\t\t.groupby(\n\t\t\tloan_demand.loan,\n\t\t\tloan_demand.loan_product,\n\t\t\tloan_demand.demand_type,\n\t\t\tloan_demand.demand_subtype,\n\t\t\tloan_demand.demand_date,\n\t\t)",
        "Lending alm_audit_report.py: include loan_product and demand_date in GROUP BY"
    )
    patch_file(
        os.path.join(BENCH_DIR, "apps/lending/lending/loan_management/report/applicant_wise_loan_security_exposure/applicant_wise_loan_security_exposure.py"),
        "\t\t.groupby(lsa.applicant, pledge.loan_security)",
        "\t\t.groupby(lsa.applicant_type, lsa.applicant, pledge.loan_security)",
        "Lending applicant_wise_loan_security_exposure.py: include applicant_type in GROUP BY"
    )

    stock_ageing_py = os.path.join(BENCH_DIR, "apps/erpnext/erpnext/stock/report/stock_ageing/stock_ageing.py")
    patch_file(
        stock_ageing_py,
        "\t\twith frappe.db.unbuffered_cursor():",
        "\t\tfrom contextlib import nullcontext\n\n\t\tcursor_ctx = nullcontext() if frappe.db.db_type == \"postgres\" else frappe.db.unbuffered_cursor()\n\t\twith cursor_ctx:",
        "ERPNext stock_ageing.py: avoid nested queries on PostgreSQL named cursor"
    )
    patch_file(
        stock_ageing_py,
        "\t\treturn sle_query.run(as_dict=True, as_iterator=True)",
        "\t\treturn sle_query.run(as_dict=True, as_iterator=(frappe.db.db_type != \"postgres\"))",
        "ERPNext stock_ageing.py: disable as_iterator on PostgreSQL"
    )

    patch_file(
        os.path.join(BENCH_DIR, "apps/helpdesk/helpdesk/helpdesk/doctype/hd_service_level_agreement/utils.py"),
        "        .where(QBSla.enabled == True)",
        "        .where(QBSla.enabled == 1)",
        "Helpdesk SLA utils.py: compare enabled to 1 instead of True on PostgreSQL"
    )
    helpdesk_doc_api = os.path.join(BENCH_DIR, "apps/helpdesk/helpdesk/api/doc.py")
    patch_file(
        helpdesk_doc_api,
        "        .where(QBDocField.hidden == False)",
        "        .where(QBDocField.hidden == 0)",
        "Helpdesk api/doc.py: compare DocField.hidden to 0 on PostgreSQL"
    )
    patch_file(
        helpdesk_doc_api,
        "        .where(QBCustomField.hidden == False)",
        "        .where(QBCustomField.hidden == 0)",
        "Helpdesk api/doc.py: compare Custom Field.hidden to 0 on PostgreSQL"
    )
    patch_file(
        os.path.join(BENCH_DIR, "apps/helpdesk/helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.py"),
        "        self.key = uuid.uuid4()",
        "        self.key = str(uuid.uuid4())",
        "Helpdesk hd_ticket.py: store stringified UUID for psycopg2 compatibility"
    )
    patch_file(
        os.path.join(BENCH_DIR, "apps/helpdesk/helpdesk/api/dashboard.py"),
        "                    * 100\n                    / Count(\n                        Case().when(sla_resolved_cond, self.ticket.name).else_(None)\n                    )",
        "                    * 100\n                    / Function(\n                        \"NULLIF\",\n                        Count(\n                            Case().when(sla_resolved_cond, self.ticket.name).else_(None)\n                        ),\n                        0,\n                    )",
        "Helpdesk api/dashboard.py: guard SLA fulfillment percentage against division by zero on PostgreSQL"
    )

    patch_file(
        os.path.join(BENCH_DIR, "apps/helpdesk/helpdesk/api/dashboard.py"),
        "        query = (\n            frappe.qb.from_(self.ticket)\n            .select(\n                Count(self.ticket.name).as_(\"total_tickets\"),\n                Function(\"DATEDIFF\", self.to_date_next, self.from_date).as_(\"days\"),\n            )\n            .where(base_cond)\n        )\n\n        result = query.run(as_dict=True)\n        total_tickets = result[0].total_tickets or 0\n        days = result[0].days or 1",
        "        query = (\n            frappe.qb.from_(self.ticket)\n            .select(\n                Count(self.ticket.name).as_(\"total_tickets\"),\n            )\n            .where(base_cond)\n        )\n\n        result = query.run(as_dict=True)\n        total_tickets = result[0].total_tickets or 0\n        days = frappe.utils.date_diff(self.to_date_next, self.from_date) or 1",
        "Helpdesk api/dashboard.py: compute date_diff in Python to avoid unknown literal overload on PostgreSQL"
    )

    print("=" * 65)
    print(" PostgreSQL compatibility patches check completed.")
    print("=" * 65)

if __name__ == "__main__":
    main()
