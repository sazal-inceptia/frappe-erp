#!/usr/bin/env python3
"""
====================================================================
scripts/test-erpnext.py
====================================================================
End-to-End Business Logic & ERPNext Module Test Suite on PostgreSQL.

Tests all required core ERPNext functionalities directly against the
PostgreSQL database:
  1. Infrastructure & Engine Verification (Ensures db_type is postgres)
  2. User Management & Authentication
  3. Company Creation
  4. Chart of Accounts Verification
  5. Warehouse Creation
  6. Customer Creation
  7. Supplier Creation
  8. Stock Entry (Material Receipt)
  9. Sales Invoice Creation & Submission
 10. Purchase Invoice Creation & Submission
 11. Payment Entry Execution
 12. Stock Reconciliation Execution
====================================================================
"""

import sys
import os

try:
    import frappe
    from frappe.utils import today, nowdate, flt
except ImportError:
    print("ERROR: frappe module not found. Run this inside the bench environment.")
    sys.exit(1)


def run_tests(site_name="erp.localhost"):
    print("=" * 70)
    print(f" ERPNext + PostgreSQL Automated Verification Suite: {site_name}")
    print("=" * 70)

    frappe.init(site=site_name)
    frappe.connect()

    # 1. Verify Database Backend Engine
    print("\n[STEP 1] Verifying Database Engine...")
    db_type = getattr(frappe.db, "type", None) or getattr(frappe.conf, "db_type", "")
    print(f"--> Detected frappe.db.type: '{db_type}'")
    if db_type != "postgres":
        raise AssertionError(f"Expected database engine 'postgres', but got '{db_type}'!")
    
    # Query PostgreSQL system version directly
    version_row = frappe.db.sql("SELECT version();")
    print(f"--> PostgreSQL Backend Version: {version_row[0][0]}")

    # Set user context as Administrator
    frappe.set_user("Administrator")

    # 2. User Management Test
    print("\n[STEP 2] Testing User Management...")
    test_user_email = "test.manager@example.com"
    if not frappe.db.exists("User", test_user_email):
        user = frappe.get_doc({
            "doctype": "User",
            "email": test_user_email,
            "first_name": "Postgres",
            "last_name": "Manager",
            "enabled": 1,
            "send_welcome_email": 0,
            "roles": [{"role": "Accounts Manager"}, {"role": "Stock Manager"}, {"role": "Sales Manager"}]
        })
        user.insert(ignore_permissions=True)
        frappe.db.commit()
        print(f"--> Created User: {test_user_email}")
    else:
        print(f"--> User {test_user_email} already exists.")

    # 3. Company Creation Test
    print("\n[STEP 3] Testing Company Creation & Chart of Accounts...")
    # Ensure default warehouse types required by Company on_update exist
    for w_type in ["Transit", "Stores", "Finished Goods", "Work In Progress"]:
        if not frappe.db.exists("Warehouse Type", w_type):
            frappe.get_doc({"doctype": "Warehouse Type", "name": w_type}).insert(ignore_permissions=True)
    frappe.db.commit()

    company_name = "PG Test Corporation"
    company_abbr = "PGTC"
    if not frappe.db.exists("Company", company_name):
        company = frappe.get_doc({
            "doctype": "Company",
            "company_name": company_name,
            "abbr": company_abbr,
            "default_currency": "USD",
            "country": "United States",
            "create_chart_of_accounts_based_on": "Standard Template"
        })
        company.insert(ignore_permissions=True)
        frappe.db.commit()
        print(f"--> Created Company: {company_name} ({company_abbr})")
    else:
        print(f"--> Company {company_name} already exists.")

    # 4. Chart of Accounts Verification
    print("\n[STEP 4] Verifying Chart of Accounts in PostgreSQL...")
    accounts_count = frappe.db.count("Account", filters={"company": company_name})
    print(f"--> Found {accounts_count} Accounts generated for {company_name}.")
    assert accounts_count > 0, "No accounts found for company!"

    # Ensure active Fiscal Year exists for 2026
    if not frappe.db.exists("Fiscal Year", "2026"):
        fy = frappe.get_doc({
            "doctype": "Fiscal Year",
            "year": "2026",
            "year_start_date": "2026-01-01",
            "year_end_date": "2026-12-31",
            "companies": [{"company": company_name}]
        })
        fy.insert(ignore_permissions=True)
        print("--> Created Fiscal Year 2026 for company.")
    frappe.db.commit()

    # 5. Warehouse Creation Test
    print("\n[STEP 5] Testing Warehouse Creation...")
    warehouse_name = f"Central Store - {company_abbr}"
    if not frappe.db.exists("Warehouse", warehouse_name):
        warehouse = frappe.get_doc({
            "doctype": "Warehouse",
            "warehouse_name": "Central Store",
            "company": company_name,
            "warehouse_type": "Stores"
        })
        warehouse.insert(ignore_permissions=True)
        frappe.db.commit()
        print(f"--> Created Warehouse: {warehouse.name}")
    else:
        print(f"--> Warehouse {warehouse_name} already exists.")

    # 6. Item Creation Test
    print("\n[STEP 6] Testing Item Master Creation...")
    if not frappe.db.exists("UOM", "Nos"):
        frappe.get_doc({"doctype": "UOM", "uom_name": "Nos"}).insert(ignore_permissions=True)
    if not frappe.db.exists("Item Group", "All Item Groups"):
        frappe.get_doc({"doctype": "Item Group", "item_group_name": "All Item Groups", "is_group": 0}).insert(ignore_permissions=True)
    frappe.db.commit()

    item_code = "PG-WIDGET-001"
    if not frappe.db.exists("Item", item_code):
        item = frappe.get_doc({
            "doctype": "Item",
            "item_code": item_code,
            "item_name": "PostgreSQL Compatible Widget",
            "item_group": "All Item Groups",
            "stock_uom": "Nos",
            "is_stock_item": 1,
            "valuation_rate": 100.0,
            "standard_rate": 150.0
        })
        item.insert(ignore_permissions=True)
        frappe.db.commit()
        print(f"--> Created Item: {item_code}")
    else:
        print(f"--> Item {item_code} already exists.")

    # 7. Customer Creation Test
    print("\n[STEP 7] Testing Customer Creation...")
    for p_type in ["Customer", "Supplier", "Employee", "Shareholder"]:
        if not frappe.db.exists("Party Type", p_type):
            frappe.get_doc({
                "doctype": "Party Type",
                "party_type": p_type,
                "account_type": "Payable" if p_type == "Supplier" else "Receivable"
            }).insert(ignore_permissions=True)

    if not frappe.db.exists("Customer Group", "Commercial"):
        frappe.get_doc({"doctype": "Customer Group", "customer_group_name": "Commercial", "is_group": 0}).insert(ignore_permissions=True)
    if not frappe.db.exists("Territory", "All Territories"):
        frappe.get_doc({"doctype": "Territory", "territory_name": "All Territories", "is_group": 0}).insert(ignore_permissions=True)
    frappe.db.commit()

    customer_name = "Acme Global Solutions"
    if not frappe.db.exists("Customer", customer_name):
        customer = frappe.get_doc({
            "doctype": "Customer",
            "customer_name": customer_name,
            "customer_type": "Company",
            "customer_group": "Commercial",
            "territory": "All Territories"
        })
        customer.insert(ignore_permissions=True)
        frappe.db.commit()
        print(f"--> Created Customer: {customer_name}")
    else:
        print(f"--> Customer {customer_name} already exists.")

    # 8. Supplier Creation Test
    print("\n[STEP 8] Testing Supplier Creation...")
    if not frappe.db.exists("Supplier Group", "Local"):
        frappe.get_doc({"doctype": "Supplier Group", "supplier_group_name": "Local", "is_group": 0}).insert(ignore_permissions=True)
    frappe.db.commit()

    supplier_name = "Global Supply Logistics"
    if not frappe.db.exists("Supplier", supplier_name):
        supplier = frappe.get_doc({
            "doctype": "Supplier",
            "supplier_name": supplier_name,
            "supplier_type": "Company",
            "supplier_group": "Local"
        })
        supplier.insert(ignore_permissions=True)
        frappe.db.commit()
        print(f"--> Created Supplier: {supplier_name}")
    else:
        print(f"--> Supplier {supplier_name} already exists.")

    # 9. Stock Entry (Material Receipt) Test
    print("\n[STEP 9] Testing Stock Entry (Material Receipt)...")
    target_warehouse = f"Central Store - {company_abbr}"
    stock_entry = frappe.get_doc({
        "doctype": "Stock Entry",
        "purpose": "Material Receipt",
        "stock_entry_type": "Material Receipt",
        "company": company_name,
        "to_warehouse": target_warehouse,
        "items": [{
            "item_code": item_code,
            "qty": 50,
            "t_warehouse": target_warehouse,
            "basic_rate": 100.0,
            "conversion_factor": 1.0,
            "uom": "Nos",
            "stock_uom": "Nos"
        }]
    })
    stock_entry.insert(ignore_permissions=True)
    stock_entry.submit()
    frappe.db.commit()
    print(f"--> Submitted Stock Entry: {stock_entry.name} (+50 units of {item_code})")

    # 10. Purchase Invoice Creation & Submission Test
    print("\n[STEP 10] Testing Purchase Invoice...")
    cost_center = frappe.db.get_value("Cost Center", {"company": company_name, "is_group": 0}, "name")
    expense_account = frappe.db.get_value("Account", {"company": company_name, "account_type": "Stock Received But Not Billed"}, "name") or \
                      frappe.db.get_value("Account", {"company": company_name, "root_type": "Expense", "is_group": 0}, "name")

    purchase_inv = frappe.get_doc({
        "doctype": "Purchase Invoice",
        "company": company_name,
        "supplier": supplier_name,
        "currency": "USD",
        "conversion_rate": 1.0,
        "posting_date": today(),
        "items": [{
            "item_code": item_code,
            "qty": 10,
            "rate": 100.0,
            "cost_center": cost_center,
            "expense_account": expense_account
        }]
    })
    purchase_inv.insert(ignore_permissions=True)
    purchase_inv.submit()
    frappe.db.commit()
    print(f"--> Submitted Purchase Invoice: {purchase_inv.name} (Total: ${purchase_inv.grand_total})")

    # 11. Sales Invoice Creation & Submission Test
    print("\n[STEP 11] Testing Sales Invoice...")
    if not frappe.db.exists("Price List", "Standard Selling"):
        frappe.get_doc({
            "doctype": "Price List",
            "price_list_name": "Standard Selling",
            "selling": 1,
            "currency": "USD"
        }).insert(ignore_permissions=True)
        frappe.db.commit()

    income_account = frappe.db.get_value("Account", {"company": company_name, "root_type": "Income", "is_group": 0}, "name")

    sales_inv = frappe.get_doc({
        "doctype": "Sales Invoice",
        "company": company_name,
        "customer": customer_name,
        "currency": "USD",
        "conversion_rate": 1.0,
        "selling_price_list": "Standard Selling",
        "price_list_currency": "USD",
        "plc_conversion_rate": 1.0,
        "posting_date": today(),
        "update_stock": 1,
        "items": [{
            "item_code": item_code,
            "qty": 5,
            "rate": 150.0,
            "warehouse": f"Central Store - {company_abbr}",
            "cost_center": cost_center,
            "income_account": income_account
        }]
    })
    sales_inv.insert(ignore_permissions=True)
    sales_inv.submit()
    frappe.db.commit()
    print(f"--> Submitted Sales Invoice: {sales_inv.name} (Total: ${sales_inv.grand_total})")

    # 12. Payment Entry Test
    print("\n[STEP 12] Testing Payment Entry against Sales Invoice...")
    paid_to_account = frappe.db.get_value("Account", {"company": company_name, "account_type": "Cash", "is_group": 0}, "name") or \
                      frappe.db.get_value("Account", {"company": company_name, "account_type": "Bank", "is_group": 0}, "name")

    if paid_to_account:
        from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
        pe = get_payment_entry(dt="Sales Invoice", dn=sales_inv.name)
        pe.paid_to = paid_to_account
        pe.reference_no = "REF-PG-001"
        pe.reference_date = today()
        pe.insert(ignore_permissions=True)
        pe.submit()
        frappe.db.commit()
        print(f"--> Submitted Payment Entry: {pe.name} for ${pe.paid_amount}")
    else:
        print("--> Skipping Payment Entry: No Cash/Bank account found.")

    # 13. Stock Reconciliation Test
    print("\n[STEP 13] Testing Stock Reconciliation...")
    reconciliation = frappe.get_doc({
        "doctype": "Stock Reconciliation",
        "company": company_name,
        "purpose": "Stock Reconciliation",
        "posting_date": today(),
        "items": [{
            "item_code": item_code,
            "warehouse": f"Central Store - {company_abbr}",
            "qty": 40,
            "valuation_rate": 100.0
        }]
    })
    reconciliation.insert(ignore_permissions=True)
    reconciliation.submit()
    frappe.db.commit()
    print(f"--> Submitted Stock Reconciliation: {reconciliation.name} (Reconciled qty to 40)")

    # 14. Frappe HR & Payroll (HRMS) Verification Test
    print("\n[STEP 14] Testing Frappe HR & Payroll (HRMS) on PostgreSQL...")
    installed_apps = frappe.get_installed_apps()
    if "hrms" in installed_apps:
        print("--> HRMS application is installed on site.")
        emp_count = frappe.db.count("Employee")
        sal_count = frappe.db.count("Salary Slip", {"docstatus": 1})
        leave_count = frappe.db.count("Leave Allocation", {"docstatus": 1})
        print(f"--> HRMS PostgreSQL Statistics: {emp_count} Employees, {leave_count} Leave Allocations, {sal_count} Submitted Salary Slips.")
        if emp_count == 0:
            raise AssertionError("HRMS is installed but no Employee records were found!")
    else:
        print("--> Skipping HRMS test: app not installed.")

    print("\n" + "=" * 70)
    print(" ALL ERPNEXT & HRMS ON POSTGRESQL MODULE TESTS PASSED SUCCESSFULLY! ")
    print("=" * 70)
    return True


if __name__ == "__main__":
    target_site = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SITE_NAME", "erp.localhost")
    success = run_tests(target_site)
    sys.exit(0 if success else 1)
