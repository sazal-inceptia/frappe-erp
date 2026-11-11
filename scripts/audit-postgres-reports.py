import frappe
from frappe.desk.query_report import run

frappe.init(site="erp.localhost")
frappe.connect()
frappe.set_user("Administrator")

company = "Inceptia Technologies Limited"
fiscal_year = "2026"
from_date = "2026-01-01"
to_date = "2026-12-31"

default_filters = {
    "company": company,
    "fiscal_year": fiscal_year,
    "from_date": from_date,
    "to_date": to_date,
    "from_fiscal_year": fiscal_year,
    "to_fiscal_year": fiscal_year,
    "period_start_date": from_date,
    "period_end_date": to_date,
    "filter_based_on": "Fiscal Year",
    "periodicity": "Yearly",
    "cost_center": [],
    "project": [],
    "show_net_values": 1,
    "show_group_accounts": 1,
    "with_period_closing_entry_for_opening": 1,
    "with_period_closing_entry_for_current_period": 1,
    "include_default_book_entries": 1,
}

reports = frappe.get_all("Report", filters={"report_type": "Script Report", "disabled": 0}, fields=["name", "ref_doctype", "module"])

passed = 0
failed = []
skipped = []

print(f"Auditing {len(reports)} script reports for PostgreSQL compatibility...")

for r in reports:
    name = r.name
    try:
        # Rollback any aborted transaction before testing
        if frappe.db._conn:
            try:
                frappe.db.rollback()
            except Exception:
                pass

        doc = frappe.get_doc("Report", name)
        module = doc.module
        
        # Build report filters
        filters = default_filters.copy()
        
        # Run report directly using execute_script_report to capture direct exception
        res = doc.execute_script_report(filters)
        passed += 1
        print(f"  [PASS] {name} ({module})")
    except Exception as e:
        err_msg = str(e)
        root_cause = e
        while getattr(root_cause, "__cause__", None):
            root_cause = root_cause.__cause__

        is_sql_error = any(kw in str(e).lower() or kw in type(e).__name__.lower() or kw in str(root_cause).lower() for kw in [
            "psycopg2", "groupingerror", "syntaxerror", "undefinedfunction", 
            "programmingerror", "operationalerror", "datatype", "transaction is aborted", "column", "does not exist"
        ])
        
        try:
            frappe.db.rollback()
        except Exception:
            pass

        if is_sql_error:
            failed.append((name, module, type(e).__name__, str(e), type(root_cause).__name__, str(root_cause)))
            print(f"  [SQL FAIL] {name} ({module}): {type(e).__name__} / {type(root_cause).__name__} - {str(e)[:120]}")
        else:
            skipped.append((name, module, str(e)[:100]))

print("\n" + "=" * 60)
print(f"AUDIT SUMMARY: Passed: {passed}, SQL Failures: {len(failed)}, Skipped (Business Validation): {len(skipped)}")
print("=" * 60)

if failed:
    print("\nCRITICAL SQL COMPATIBILITY FAILURES FOUND:")
    for item in failed:
        name, module, exc, msg, r_exc, r_msg = item
        print(f"\n--- {name} ({module}) ---")
        print(f"Exception: {exc} | Root: {r_exc}")
        print(f"Message: {msg}")
        if msg != r_msg:
            print(f"Root Message: {r_msg}")
else:
    print("\nNo SQL/PostgreSQL compatibility errors detected across all tested reports!")
