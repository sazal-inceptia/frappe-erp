#!/usr/bin/env python3
"""
====================================================================
scripts/seed-dummy-data.py
====================================================================
Comprehensive dummy data seeder for Inceptia Technologies Limited
on PostgreSQL. Generates a realistic, enterprise-grade business dataset
covering:
  - Company & Global Defaults
  - Chart of Accounts & Dedicated Bank Account
  - Cost Centers & Departments
  - Warehouses & Item Groups
  - Items Master (Hardware, Software/SaaS, Consulting Services)
  - Customers & Suppliers
  - Stock Entries (Initial Material Receipts & Valuation)
  - Purchasing Workflow (Purchase Order, Receipt, Invoice, Payment)
  - Sales Workflow (Quotation, Sales Order, Delivery, Invoicing, Payment)
  - HR (Designations, Departments, Employees)
  - Projects, Tasks & CRM (Leads, Opportunities)
====================================================================
"""

import sys
import os
import frappe
from frappe.utils import today, add_days, add_months, nowdate, flt
from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

def log(msg):
    print(f"[+] {msg}")

def ensure_uom(uom_name):
    if not frappe.db.exists("UOM", uom_name):
        doc = frappe.get_doc({"doctype": "UOM", "uom_name": uom_name})
        doc.insert(ignore_permissions=True)
        log(f"Created UOM: {uom_name}")

def ensure_item_group(group_name, parent="All Item Groups"):
    if not frappe.db.exists("Item Group", group_name):
        doc = frappe.get_doc({
            "doctype": "Item Group",
            "item_group_name": group_name,
            "parent_item_group": parent,
            "is_group": 0
        })
        doc.insert(ignore_permissions=True)
        log(f"Created Item Group: {group_name}")

def ensure_customer_group(group_name):
    if not frappe.db.exists("Customer Group", group_name):
        doc = frappe.get_doc({
            "doctype": "Customer Group",
            "customer_group_name": group_name,
            "parent_customer_group": "All Customer Groups",
            "is_group": 0
        })
        doc.insert(ignore_permissions=True)
        log(f"Created Customer Group: {group_name}")

def ensure_supplier_group(group_name):
    if not frappe.db.exists("Supplier Group", group_name):
        doc = frappe.get_doc({
            "doctype": "Supplier Group",
            "supplier_group_name": group_name,
            "parent_supplier_group": "All Supplier Groups",
            "is_group": 0
        })
        doc.insert(ignore_permissions=True)
        log(f"Created Supplier Group: {group_name}")

def ensure_territory(territory_name):
    if not frappe.db.exists("Territory", territory_name):
        doc = frappe.get_doc({
            "doctype": "Territory",
            "territory_name": territory_name,
            "parent_territory": "All Territories",
            "is_group": 0
        })
        doc.insert(ignore_permissions=True)
        log(f"Created Territory: {territory_name}")

def ensure_gender(gender_name):
    if not frappe.db.exists("Gender", gender_name):
        frappe.get_doc({"doctype": "Gender", "gender": gender_name}).insert(ignore_permissions=True)
        log(f"Created Gender: {gender_name}")

def main():
    site_name = os.environ.get("SITE_NAME", "erp.localhost")
    print("=" * 70)
    print(" SEEDING DUMMY BUSINESS DATA: INCEPTIA TECHNOLOGIES LIMITED")
    print(f" Site: {site_name} | Database Engine: PostgreSQL")
    print("=" * 70)

    frappe.init(site=site_name)
    frappe.connect()

    company_name = "Inceptia Technologies Limited"
    company_abbr = "ITL"
    currency = "USD"
    country = "United States"

    # ------------------------------------------------------------------
    # 1. Company, Chart of Accounts & Global Defaults
    # ------------------------------------------------------------------
    print("\n--- [1/10] Verifying Company & Global Configuration ---")
    if not frappe.db.exists("Company", company_name):
        company = frappe.get_doc({
            "doctype": "Company",
            "company_name": company_name,
            "abbr": company_abbr,
            "default_currency": currency,
            "country": country,
            "create_chart_of_accounts_based_on": "Standard Template"
        })
        company.insert(ignore_permissions=True)
        log(f"Created Company: {company_name} ({company_abbr})")
    else:
        company = frappe.get_doc("Company", company_name)
        log(f"Company already exists: {company_name}")

    # Set as Default Company in Global Defaults
    global_defaults = frappe.get_single("Global Defaults")
    global_defaults.default_company = company_name
    global_defaults.default_currency = currency
    global_defaults.country = country
    global_defaults.save(ignore_permissions=True)
    log(f"Set Global Defaults: default_company='{company_name}', currency='{currency}'")

    # Ensure Fiscal Year 2026 includes Company
    if frappe.db.exists("Fiscal Year", "2026"):
        fy = frappe.get_doc("Fiscal Year", "2026")
        if not any(c.company == company_name for c in fy.companies):
            fy.append("companies", {"company": company_name})
            fy.save(ignore_permissions=True)
            log("Added Company to Fiscal Year 2026")
    else:
        fy = frappe.get_doc({
            "doctype": "Fiscal Year",
            "year": "2026",
            "year_start_date": "2026-01-01",
            "year_end_date": "2026-12-31",
            "companies": [{"company": company_name}]
        })
        fy.insert(ignore_permissions=True)
        log("Created Fiscal Year 2026")

    # Create Leaf Bank Account under Bank Accounts - ITL
    bank_account_name = f"Inceptia Operating Bank - {company_abbr}"
    if not frappe.db.exists("Account", bank_account_name):
        bank_acc = frappe.get_doc({
            "doctype": "Account",
            "account_name": "Inceptia Operating Bank",
            "company": company_name,
            "parent_account": f"Bank Accounts - {company_abbr}",
            "account_type": "Bank",
            "currency": currency,
            "is_group": 0
        })
        bank_acc.insert(ignore_permissions=True)
        log(f"Created Bank Account: {bank_account_name}")
    else:
        log(f"Bank Account already exists: {bank_account_name}")

    # Update Company Default Accounts
    company.reload()
    company.default_bank_account = bank_account_name
    if frappe.db.exists("Account", f"Cash - {company_abbr}"):
        company.default_cash_account = f"Cash - {company_abbr}"
    if frappe.db.exists("Account", f"Cost of Goods Sold - {company_abbr}"):
        company.default_expense_account = f"Cost of Goods Sold - {company_abbr}"
    if frappe.db.exists("Account", f"Sales - {company_abbr}"):
        company.default_income_account = f"Sales - {company_abbr}"
    if frappe.db.exists("Account", f"Debtors - {company_abbr}"):
        company.default_receivable_account = f"Debtors - {company_abbr}"
    if frappe.db.exists("Account", f"Creditors - {company_abbr}"):
        company.default_payable_account = f"Creditors - {company_abbr}"
    company.save(ignore_permissions=True)
    frappe.db.commit()

    # ------------------------------------------------------------------
    # 2. Cost Centers
    # ------------------------------------------------------------------
    print("\n--- [2/10] Configuring Cost Centers ---")
    parent_cc = f"{company_name} - {company_abbr}"
    cost_centers = [
        "Engineering",
        "Sales & Marketing",
        "Customer Operations",
    ]
    for cc_name in cost_centers:
        full_cc = f"{cc_name} - {company_abbr}"
        if not frappe.db.exists("Cost Center", full_cc):
            cc_doc = frappe.get_doc({
                "doctype": "Cost Center",
                "cost_center_name": cc_name,
                "company": company_name,
                "parent_cost_center": parent_cc,
                "is_group": 0
            })
            cc_doc.insert(ignore_permissions=True)
            log(f"Created Cost Center: {full_cc}")
        else:
            log(f"Cost Center exists: {full_cc}")
    frappe.db.commit()

    # ------------------------------------------------------------------
    # 3. Item Groups & Items Master
    # ------------------------------------------------------------------
    print("\n--- [3/10] Creating Item Groups & Catalog Items ---")
    for u in ["Nos", "Hour", "Month"]:
        ensure_uom(u)

    ensure_item_group("Hardware & Devices")
    ensure_item_group("Software & SaaS")
    ensure_item_group("Professional IT Services")

    items_data = [
        {
            "item_code": "ITL-SRV-X100",
            "item_name": "Inceptia Enterprise Rack Server 2U (Dual Xeon 64-Core, 256GB RAM, 8TB NVMe)",
            "item_group": "Hardware & Devices",
            "stock_uom": "Nos",
            "is_stock_item": 1,
            "valuation_method": "FIFO",
            "standard_rate": 5200.0,
            "buying_cost": 3500.0,
            "default_warehouse": f"Stores - {company_abbr}"
        },
        {
            "item_code": "ITL-LAP-P16",
            "item_name": "Inceptia DevBook Pro 16-inch (64GB RAM, 2TB SSD, High-Res Mini-LED)",
            "item_group": "Hardware & Devices",
            "stock_uom": "Nos",
            "is_stock_item": 1,
            "valuation_method": "FIFO",
            "standard_rate": 2650.0,
            "buying_cost": 1800.0,
            "default_warehouse": f"Stores - {company_abbr}"
        },
        {
            "item_code": "ITL-SW-CORE",
            "item_name": "Inceptia 100G Cloud Core Switch (32-Port QSFP28 Enterprise)",
            "item_group": "Hardware & Devices",
            "stock_uom": "Nos",
            "is_stock_item": 1,
            "valuation_method": "FIFO",
            "standard_rate": 3400.0,
            "buying_cost": 2200.0,
            "default_warehouse": f"Stores - {company_abbr}"
        },
        {
            "item_code": "ITL-SAAS-CORP",
            "item_name": "Inceptia Cloud ERP & AI SaaS Platform License (Annual Multi-Seat)",
            "item_group": "Software & SaaS",
            "stock_uom": "Nos",
            "is_stock_item": 0,
            "standard_rate": 7200.0,
            "buying_cost": 4000.0
        },
        {
            "item_code": "ITL-SVC-ENG",
            "item_name": "Principal Cloud Architecture & DevOps Consulting (Per Hour)",
            "item_group": "Professional IT Services",
            "stock_uom": "Hour",
            "is_stock_item": 0,
            "standard_rate": 220.0,
            "buying_cost": 120.0
        },
        {
            "item_code": "ITL-SVC-SLA",
            "item_name": "24/7 Mission-Critical Enterprise Support & Monitoring SLA (Monthly)",
            "item_group": "Professional IT Services",
            "stock_uom": "Month",
            "is_stock_item": 0,
            "standard_rate": 1500.0,
            "buying_cost": 800.0
        }
    ]

    for idata in items_data:
        code = idata["item_code"]
        if not frappe.db.exists("Item", code):
            doc = frappe.get_doc({
                "doctype": "Item",
                "item_code": code,
                "item_name": idata["item_name"],
                "item_group": idata["item_group"],
                "stock_uom": idata["stock_uom"],
                "is_stock_item": idata["is_stock_item"],
                "valuation_method": idata.get("valuation_method", "FIFO"),
                "standard_rate": idata["standard_rate"],
                "opening_stock": 0,
                "description": idata["item_name"]
            })
            if idata.get("default_warehouse"):
                doc.append("item_defaults", {
                    "company": company_name,
                    "default_warehouse": idata["default_warehouse"]
                })
            doc.insert(ignore_permissions=True)
            log(f"Created Item: {code} ({idata['item_name'][:40]}...)")
        else:
            log(f"Item exists: {code}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 4. Suppliers & Customers
    # ------------------------------------------------------------------
    print("\n--- [4/10] Registering Suppliers and Customers ---")
    ensure_supplier_group("Hardware Component Vendors")
    ensure_supplier_group("Cloud Infrastructure Providers")

    suppliers = [
        {"name": "Silicon Fabricators Inc.", "group": "Hardware Component Vendors"},
        {"name": "CloudScale Networks Corp", "group": "Cloud Infrastructure Providers"},
        {"name": "Global Micro Devices LLC", "group": "Hardware Component Vendors"},
    ]
    for s in suppliers:
        if not frappe.db.exists("Supplier", s["name"]):
            s_doc = frappe.get_doc({
                "doctype": "Supplier",
                "supplier_name": s["name"],
                "supplier_group": s["group"],
                "supplier_type": "Company",
                "country": country
            })
            s_doc.insert(ignore_permissions=True)
            log(f"Created Supplier: {s['name']}")
        else:
            log(f"Supplier exists: {s['name']}")

    ensure_customer_group("Enterprise Technology")
    ensure_customer_group("Financial Services")
    ensure_customer_group("Government & Healthcare")

    customers = [
        {"name": "Apex Global Financial Technologies", "group": "Financial Services"},
        {"name": "CyberQuantum Defense Systems", "group": "Enterprise Technology"},
        {"name": "NovaBio Health Diagnostics", "group": "Government & Healthcare"},
        {"name": "Starlight Media Streaming Corp", "group": "Enterprise Technology"},
    ]
    for c in customers:
        if not frappe.db.exists("Customer", c["name"]):
            c_doc = frappe.get_doc({
                "doctype": "Customer",
                "customer_name": c["name"],
                "customer_group": c["group"],
                "customer_type": "Company",
                "territory": "United States"
            })
            c_doc.insert(ignore_permissions=True)
            log(f"Created Customer: {c['name']}")
        else:
            log(f"Customer exists: {c['name']}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 5. Inventory Stock Receipt (Material Receipt)
    # ------------------------------------------------------------------
    print("\n--- [5/10] Inbounding Initial Inventory (Stock Entry) ---")
    wh_target = f"Stores - {company_abbr}"
    receipt_items = [
        {"item_code": "ITL-SRV-X100", "qty": 30, "rate": 3500.0},
        {"item_code": "ITL-LAP-P16", "qty": 80, "rate": 1800.0},
        {"item_code": "ITL-SW-CORE", "qty": 50, "rate": 2200.0},
    ]

    # Check if stock exists already for ITL
    existing_stock = frappe.db.get_value(
        "Bin",
        {"item_code": "ITL-SRV-X100", "warehouse": wh_target},
        "actual_qty"
    )
    if not existing_stock or existing_stock == 0:
        se = frappe.get_doc({
            "doctype": "Stock Entry",
            "purpose": "Material Receipt",
            "stock_entry_type": "Material Receipt",
            "company": company_name,
            "to_warehouse": wh_target,
            "items": [
                {
                    "item_code": row["item_code"],
                    "qty": row["qty"],
                    "t_warehouse": wh_target,
                    "basic_rate": row["rate"],
                    "conversion_factor": 1.0,
                    "uom": "Nos",
                    "stock_uom": "Nos"
                }
                for row in receipt_items
            ]
        })
        se.insert(ignore_permissions=True)
        se.submit()
        frappe.db.commit()
        log(f"Submitted Material Receipt: {se.name} (Valuation: ${se.total_amount:,.2f})")
    else:
        log(f"Inventory already inbounded for {wh_target} (Current SRV Qty: {existing_stock})")

    # ------------------------------------------------------------------
    # 6. Purchasing Workflow (PO -> PINV -> Payment Entry)
    # ------------------------------------------------------------------
    print("\n--- [6/10] Executing Purchasing & Vendor Payable Workflow ---")
    supplier_name = "Silicon Fabricators Inc."
    cost_center = f"Engineering - {company_abbr}"

    po_count = frappe.db.count("Purchase Order", filters={"company": company_name, "supplier": supplier_name})
    if po_count == 0:
        po = frappe.get_doc({
            "doctype": "Purchase Order",
            "company": company_name,
            "supplier": supplier_name,
            "currency": currency,
            "conversion_rate": 1.0,
            "schedule_date": add_days(today(), 7),
            "items": [
                {
                    "item_code": "ITL-SRV-X100",
                    "qty": 10,
                    "rate": 3500.0,
                    "schedule_date": add_days(today(), 7),
                    "warehouse": wh_target
                }
            ]
        })
        po.insert(ignore_permissions=True)
        po.submit()
        log(f"Submitted Purchase Order: {po.name} (${po.grand_total:,.2f})")

        # Purchase Invoice
        pinv = frappe.get_doc({
            "doctype": "Purchase Invoice",
            "company": company_name,
            "supplier": supplier_name,
            "currency": currency,
            "conversion_rate": 1.0,
            "posting_date": today(),
            "items": [
                {
                    "item_code": "ITL-SRV-X100",
                    "qty": 10,
                    "rate": 3500.0,
                    "purchase_order": po.name,
                    "expense_account": f"Stock Received But Not Billed - {company_abbr}",
                    "cost_center": cost_center
                }
            ]
        })
        pinv.insert(ignore_permissions=True)
        pinv.submit()
        log(f"Submitted Purchase Invoice: {pinv.name} (${pinv.grand_total:,.2f})")

        # Payment Entry (Supplier Payout)
        pay_entry = get_payment_entry("Purchase Invoice", pinv.name, bank_account=bank_account_name)
        pay_entry.reference_no = "WIRE-SUPP-2026-001"
        pay_entry.reference_date = today()
        pay_entry.paid_amount = pinv.outstanding_amount
        pay_entry.received_amount = pinv.outstanding_amount
        pay_entry.insert(ignore_permissions=True)
        pay_entry.submit()
        log(f"Submitted Outgoing Payment Entry: {pay_entry.name} (${pay_entry.paid_amount:,.2f}) to {supplier_name}")
        frappe.db.commit()
    else:
        log("Purchasing cycle already populated for Inceptia Technologies Limited.")

    # ------------------------------------------------------------------
    # 7. Sales Workflow (Quotations, Orders, Deliveries, Invoices, Receipts)
    # ------------------------------------------------------------------
    print("\n--- [7/10] Executing Sales & Revenue Workflow ---")
    cust_1 = "Apex Global Financial Technologies"
    cust_2 = "CyberQuantum Defense Systems"
    cust_3 = "NovaBio Health Diagnostics"

    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note, make_sales_invoice

    # Transaction 1: Fully Delivered and Paid ($79,000)
    if not frappe.db.exists("Sales Order", {"customer": cust_1, "company": company_name}):
        so_1 = frappe.get_doc({
            "doctype": "Sales Order",
            "company": company_name,
            "customer": cust_1,
            "currency": currency,
            "delivery_date": add_days(today(), 14),
            "items": [
                {"item_code": "ITL-SRV-X100", "qty": 6, "rate": 5200.0, "delivery_date": add_days(today(), 14), "warehouse": wh_target},
                {"item_code": "ITL-LAP-P16", "qty": 12, "rate": 2650.0, "delivery_date": add_days(today(), 14), "warehouse": wh_target},
                {"item_code": "ITL-SAAS-CORP", "qty": 1, "rate": 7200.0, "delivery_date": add_days(today(), 14)},
                {"item_code": "ITL-SVC-ENG", "qty": 40, "rate": 220.0, "delivery_date": add_days(today(), 14)},
            ]
        })
        so_1.insert(ignore_permissions=True)
        so_1.submit()
        log(f"Submitted Sales Order #1: {so_1.name} for {cust_1} (${so_1.grand_total:,.2f})")

        dn_1 = make_delivery_note(so_1.name)
        dn_1.insert(ignore_permissions=True)
        dn_1.submit()
        log(f"Submitted Delivery Note: {dn_1.name} (Dispatched Servers & DevBooks)")

        sinv_1 = make_sales_invoice(so_1.name)
        sinv_1.insert(ignore_permissions=True)
        sinv_1.submit()
        log(f"Submitted Sales Invoice #1: {sinv_1.name} (${sinv_1.grand_total:,.2f})")

        pay_in_1 = get_payment_entry("Sales Invoice", sinv_1.name, bank_account=bank_account_name)
        pay_in_1.reference_no = "ACH-APEX-99210"
        pay_in_1.reference_date = today()
        pay_in_1.paid_amount = sinv_1.outstanding_amount
        pay_in_1.received_amount = sinv_1.outstanding_amount
        pay_in_1.insert(ignore_permissions=True)
        pay_in_1.submit()
        log(f"Submitted Incoming Payment Entry: {pay_in_1.name} (${pay_in_1.paid_amount:,.2f}) from {cust_1}")
        frappe.db.commit()
    else:
        log(f"Sales Order #1 for {cust_1} already exists.")
        # Ensure payment entry exists if invoice is unpaid
        sinv_1_name = frappe.db.get_value("Sales Invoice", {"customer": cust_1, "company": company_name, "docstatus": 1}, "name")
        if sinv_1_name and not frappe.db.exists("Payment Entry", {"party": cust_1, "company": company_name, "payment_type": "Receive"}):
            sinv_doc = frappe.get_doc("Sales Invoice", sinv_1_name)
            if sinv_doc.outstanding_amount > 0:
                pay_in_1 = get_payment_entry("Sales Invoice", sinv_1_name, bank_account=bank_account_name)
                pay_in_1.reference_no = "ACH-APEX-99210"
                pay_in_1.reference_date = today()
                pay_in_1.paid_amount = sinv_doc.outstanding_amount
                pay_in_1.received_amount = sinv_doc.outstanding_amount
                pay_in_1.insert(ignore_permissions=True)
                pay_in_1.submit()
                log(f"Submitted Incoming Payment Entry: {pay_in_1.name} (${pay_in_1.paid_amount:,.2f}) from {cust_1}")
                frappe.db.commit()

    # Transaction 2: Billed with Active Accounts Receivable Outstanding ($46,000)
    if not frappe.db.exists("Sales Order", {"customer": cust_2, "company": company_name}):
        so_2 = frappe.get_doc({
            "doctype": "Sales Order",
            "company": company_name,
            "customer": cust_2,
            "currency": currency,
            "delivery_date": add_days(today(), 10),
            "items": [
                {"item_code": "ITL-SW-CORE", "qty": 4, "rate": 3400.0, "delivery_date": add_days(today(), 10), "warehouse": wh_target},
                {"item_code": "ITL-SAAS-CORP", "qty": 2, "rate": 7200.0, "delivery_date": add_days(today(), 10)},
                {"item_code": "ITL-SVC-SLA", "qty": 12, "rate": 1500.0, "delivery_date": add_days(today(), 10)},
            ]
        })
        so_2.insert(ignore_permissions=True)
        so_2.submit()
        log(f"Submitted Sales Order #2: {so_2.name} for {cust_2} (${so_2.grand_total:,.2f})")

        dn_2 = make_delivery_note(so_2.name)
        dn_2.insert(ignore_permissions=True)
        dn_2.submit()
        log(f"Submitted Delivery Note: {dn_2.name} (Dispatched Core Switches)")

        sinv_2 = make_sales_invoice(so_2.name)
        sinv_2.insert(ignore_permissions=True)
        sinv_2.submit()
        log(f"Submitted Sales Invoice #2 (Active Receivable): {sinv_2.name} (${sinv_2.grand_total:,.2f}) [UNPAID]")
        frappe.db.commit()
    else:
        log(f"Sales Order #2 for {cust_2} already exists.")

    # Transaction 3: Active In-Progress Order ($27,800)
    if not frappe.db.exists("Sales Order", {"customer": cust_3, "company": company_name}):
        so_3 = frappe.get_doc({
            "doctype": "Sales Order",
            "company": company_name,
            "customer": cust_3,
            "currency": currency,
            "delivery_date": add_days(today(), 21),
            "items": [
                {"item_code": "ITL-LAP-P16", "qty": 8, "rate": 2650.0, "delivery_date": add_days(today(), 21), "warehouse": wh_target},
                {"item_code": "ITL-SVC-ENG", "qty": 30, "rate": 220.0, "delivery_date": add_days(today(), 21)},
            ]
        })
        so_3.insert(ignore_permissions=True)
        so_3.submit()
        log(f"Submitted Sales Order #3 (Pending Fulfillment): {so_3.name} for {cust_3} (${so_3.grand_total:,.2f})")
        frappe.db.commit()
    else:
        log(f"Sales Order #3 for {cust_3} already exists.")

    # ------------------------------------------------------------------
    # 8. Human Resources (Departments, Designations, Employees)
    # ------------------------------------------------------------------
    print("\n--- [8/10] Establishing Organizational Structure & Employees ---")
    departments = [
        "Executive Leadership",
        "Cloud & Core Engineering",
        "Global Sales & Marketing",
        "Customer Success & Support"
    ]
    parent_dept = "All Departments"
    for dname in departments:
        full_dept = f"{dname} - {company_abbr}"
        if not frappe.db.exists("Department", full_dept):
            d_doc = frappe.get_doc({
                "doctype": "Department",
                "department_name": dname,
                "company": company_name,
                "parent_department": parent_dept,
                "is_group": 0
            })
            d_doc.insert(ignore_permissions=True)
            log(f"Created Department: {full_dept}")
        else:
            log(f"Department exists: {full_dept}")

    designations = [
        "Chief Executive Officer",
        "VP of Engineering",
        "Principal Cloud Architect",
        "Senior Site Reliability Engineer",
        "Director of Global Sales"
    ]
    for des in designations:
        if not frappe.db.exists("Designation", des):
            frappe.get_doc({"doctype": "Designation", "designation_name": des}).insert(ignore_permissions=True)
            log(f"Created Designation: {des}")

    for g in ["Male", "Female", "Other"]:
        ensure_gender(g)

    employees_data = [
        {"first_name": "Marcus", "last_name": "Vance", "designation": "Chief Executive Officer", "dept": f"Executive Leadership - {company_abbr}", "gender": "Male", "dob": "1982-04-12"},
        {"first_name": "Elena", "last_name": "Rostova", "designation": "VP of Engineering", "dept": f"Cloud & Core Engineering - {company_abbr}", "gender": "Female", "dob": "1986-09-23"},
        {"first_name": "Aiden", "last_name": "Thorne", "designation": "Principal Cloud Architect", "dept": f"Cloud & Core Engineering - {company_abbr}", "gender": "Male", "dob": "1989-11-05"},
        {"first_name": "Maya", "last_name": "Patel", "designation": "Senior Site Reliability Engineer", "dept": f"Cloud & Core Engineering - {company_abbr}", "gender": "Female", "dob": "1992-07-19"},
        {"first_name": "Lucas", "last_name": "Sterling", "designation": "Director of Global Sales", "dept": f"Global Sales & Marketing - {company_abbr}", "gender": "Male", "dob": "1985-02-28"},
    ]
    for emp in employees_data:
        emp_filter = {"first_name": emp["first_name"], "last_name": emp["last_name"], "company": company_name}
        if not frappe.db.exists("Employee", emp_filter):
            edoc = frappe.get_doc({
                "doctype": "Employee",
                "first_name": emp["first_name"],
                "last_name": emp["last_name"],
                "company": company_name,
                "designation": emp["designation"],
                "department": emp["dept"],
                "gender": emp["gender"],
                "date_of_birth": emp["dob"],
                "date_of_joining": "2024-01-15",
                "status": "Active"
            })
            edoc.insert(ignore_permissions=True)
            log(f"Created Employee: {edoc.name} - {emp['first_name']} {emp['last_name']} ({emp['designation']})")
        else:
            log(f"Employee exists: {emp['first_name']} {emp['last_name']}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 9. Projects & Tasks
    # ------------------------------------------------------------------
    print("\n--- [9/10] Creating Enterprise Projects & Tasks ---")
    projects_data = [
        {
            "name": "Apex Multi-Region Cloud Modernization",
            "customer": cust_1,
            "priority": "High",
            "estimated_costing": 79000.0,
            "tasks": [
                {"title": "Infrastructure Architecture Design & Security Blueprint", "status": "Completed"},
                {"title": "Automated Terraform & Kubernetes Multi-Region Provisioning", "status": "Completed"},
                {"title": "PostgreSQL High-Availability Clustering & Replication Testing", "status": "Working"},
                {"title": "Production Cutover & Workload Traffic Migration", "status": "Open"},
            ]
        },
        {
            "name": "CyberQuantum Defense Cloud Transformation",
            "customer": cust_2,
            "priority": "Medium",
            "estimated_costing": 46000.0,
            "tasks": [
                {"title": "Zero-Trust Perimeter & Mutual TLS Integration", "status": "Working"},
                {"title": "Core 100G Switch Hardware Integration & Testing", "status": "Open"},
            ]
        },
        {
            "name": "Inceptia ERP Platform NextGen Roadmap",
            "customer": None,
            "priority": "High",
            "estimated_costing": 50000.0,
            "tasks": [
                {"title": "Native PostgreSQL Dialect Acceleration & Index Tuning", "status": "Completed"},
                {"title": "Custom Commercial ERP Product Modules Definition", "status": "Working"},
            ]
        }
    ]

    for p in projects_data:
        p_name = p["name"]
        proj_filter = {"project_name": p_name, "company": company_name}
        if not frappe.db.exists("Project", proj_filter):
            pdoc = frappe.get_doc({
                "doctype": "Project",
                "project_name": p_name,
                "company": company_name,
                "customer": p.get("customer"),
                "priority": p["priority"],
                "status": "Open",
                "expected_start_date": today(),
                "expected_end_date": add_months(today(), 3),
                "estimated_costing": p["estimated_costing"]
            })
            pdoc.insert(ignore_permissions=True)
            log(f"Created Project: {pdoc.name} - {p_name}")

            for t in p["tasks"]:
                tdoc = frappe.get_doc({
                    "doctype": "Task",
                    "subject": t["title"],
                    "project": pdoc.name,
                    "company": company_name,
                    "status": t["status"],
                    "priority": p["priority"],
                    "exp_start_date": today(),
                    "exp_end_date": add_days(today(), 14)
                })
                tdoc.insert(ignore_permissions=True)
                log(f"  -> Added Task: {t['title']} [{t['status']}]")
        else:
            log(f"Project exists: {p_name}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 10. CRM Leads & Pipeline Opportunities
    # ------------------------------------------------------------------
    print("\n--- [10/10] Seeding CRM Leads & Sales Pipeline ---")
    leads_data = [
        {"lead_name": "Nexus Horizon Financial Corp", "email": "vp.engineering@nexushorizon.example.com", "source": "Campaign", "status": "Open"},
        {"lead_name": "Vanguard Biotech Analytics", "email": "cio@vanguardbiotech.example.com", "source": "Direct Contact", "status": "Interested"},
        {"lead_name": "Stratosphere Cloud Robotics", "email": "operations@stratosphere.example.com", "source": "Walk In", "status": "Converted"},
    ]
    for ld in leads_data:
        if not frappe.db.exists("Lead", {"email_id": ld["email"]}):
            doc = frappe.get_doc({
                "doctype": "Lead",
                "lead_name": ld["lead_name"],
                "email_id": ld["email"],
                "company": company_name,
                "source": ld["source"],
                "status": ld["status"]
            })
            doc.insert(ignore_permissions=True)
            log(f"Created Lead: {ld['lead_name']} ({ld['status']})")
        else:
            log(f"Lead exists: {ld['lead_name']}")

    opportunities_data = [
        {
            "party_name": cust_1,
            "opportunity_from": "Customer",
            "opportunity_amount": 120000.0,
            "probability": 75.0,
            "stage": "Proposal/Price Quote"
        },
        {
            "party_name": "Starlight Media Streaming Corp",
            "opportunity_from": "Customer",
            "opportunity_amount": 85000.0,
            "probability": 50.0,
            "stage": "Needs Analysis"
        }
    ]
    for opp in opportunities_data:
        opp_filter = {"party_name": opp["party_name"], "company": company_name}
        if not frappe.db.exists("Opportunity", opp_filter):
            odoc = frappe.get_doc({
                "doctype": "Opportunity",
                "company": company_name,
                "opportunity_from": opp["opportunity_from"],
                "party_name": opp["party_name"],
                "opportunity_amount": opp["opportunity_amount"],
                "probability": opp["probability"],
                "status": "Open",
                "currency": currency
            })
            odoc.insert(ignore_permissions=True)
            log(f"Created Opportunity for {opp['party_name']} (${opp['opportunity_amount']:,.2f})")
        else:
            log(f"Opportunity exists for: {opp['party_name']}")

    frappe.db.commit()

    print("\n" + "=" * 70)
    print(" ALL DUMMY DATA SEEDING COMPLETED FOR INCEPTIA TECHNOLOGIES LIMITED!")
    print("=" * 70)
    frappe.destroy()

if __name__ == "__main__":
    main()
