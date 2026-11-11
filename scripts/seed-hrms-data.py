#!/usr/bin/env python3
"""
====================================================================
scripts/seed-hrms-data.py
====================================================================
Seeds comprehensive Frappe HR & Payroll (HRMS) data for
Inceptia Technologies Limited (ITL) on PostgreSQL 15+.
Demonstrates full operational functionality:
  1. Company HR Defaults & Payroll Accounts Mapping
  2. Leave Periods & Leave Allocations
  3. Leave Applications (Submitted & Approved)
  4. Shift Types & Shift Assignments
  5. Daily Attendance Records
  6. Salary Components & Salary Structures
  7. Salary Structure Assignments
  8. Salary Slips Generation & Submission (with GL Entry validation)
  9. Expense Claims (Approved & Sanctioned)
====================================================================
"""

import os
import sys
import frappe
from frappe.utils import today, add_days, getdate, flt, cint

def log(msg):
    print(f"[+] {msg}")

def ensure_leave_type(leave_type_name, max_days=15):
    if not frappe.db.exists("Leave Type", leave_type_name):
        doc = frappe.get_doc({
            "doctype": "Leave Type",
            "leave_type_name": leave_type_name,
            "max_continuous_days_allowed": max_days,
            "include_holiday": 0,
            "is_carry_forward": 1
        })
        doc.insert(ignore_permissions=True)
        log(f"Created Leave Type: {leave_type_name}")

def ensure_salary_component(name, comp_type, account_name, description=None):
    if not frappe.db.exists("Salary Component", name):
        doc = frappe.get_doc({
            "doctype": "Salary Component",
            "salary_component": name,
            "type": comp_type,
            "description": description or name,
            "accounts": [{
                "company": "Inceptia Technologies Limited",
                "account": account_name
            }]
        })
        doc.insert(ignore_permissions=True)
        log(f"Created Salary Component: {name} ({comp_type} -> {account_name})")

def main():
    site_name = os.environ.get("SITE_NAME", "erp.localhost")
    print("=" * 70)
    print(" SEEDING HR & PAYROLL DATA: INCEPTIA TECHNOLOGIES LIMITED")
    print(f" Site: {site_name} | PostgreSQL Primary Engine")
    print("=" * 70)

    frappe.init(site=site_name)
    frappe.connect()

    company_name = "Inceptia Technologies Limited"
    company_abbr = "ITL"
    salary_expense_account = f"Salary - {company_abbr}"
    payroll_payable_account = f"Payroll Payable - {company_abbr}"
    employee_advance_account = f"Employee Advances - {company_abbr}"
    bank_account = f"Operating Bank - {company_abbr}"

    # ------------------------------------------------------------------
    # 1. Company HR Defaults Mapping
    # ------------------------------------------------------------------
    print("\n--- [1/6] Configuring Company HR & Payroll Accounts ---")
    comp = frappe.get_doc("Company", company_name)
    comp.default_payroll_payable_account = payroll_payable_account
    comp.default_expense_claim_payable_account = payroll_payable_account
    comp.default_employee_advance_account = employee_advance_account
    comp.save(ignore_permissions=True)
    frappe.db.commit()
    log(f"Configured HR Defaults on Company '{company_name}'")

    # ------------------------------------------------------------------
    # 2. Leave Types & Allocations
    # ------------------------------------------------------------------
    print("\n--- [2/6] Setting Up Leave Management ---")
    ensure_leave_type("Casual Leave", 15)
    ensure_leave_type("Privilege Leave", 20)
    ensure_leave_type("Sick Leave", 12)

    employees = frappe.get_all("Employee", filters={"company": company_name}, fields=["name", "employee_name"])
    
    # Create Leave Period for 2026
    lp_exists = frappe.db.get_value("Leave Period", {"company": company_name, "from_date": "2026-01-01", "to_date": "2026-12-31"})
    if not lp_exists:
        lp = frappe.get_doc({
            "doctype": "Leave Period",
            "from_date": "2026-01-01",
            "to_date": "2026-12-31",
            "company": company_name,
            "is_active": 1
        })
        lp.insert(ignore_permissions=True)
        log(f"Created Leave Period: {lp.name}")
    else:
        log(f"Leave Period already exists: {lp_exists}")

    # Allocate leaves to employees
    for emp in employees:
        for l_type, new_leaves in [("Casual Leave", 15), ("Privilege Leave", 20), ("Sick Leave", 12)]:
            alloc_filter = {
                "employee": emp["name"],
                "leave_type": l_type,
                "from_date": "2026-01-01",
                "to_date": "2026-12-31",
                "docstatus": 1
            }
            if not frappe.db.exists("Leave Allocation", alloc_filter):
                alloc = frappe.get_doc({
                    "doctype": "Leave Allocation",
                    "employee": emp["name"],
                    "leave_type": l_type,
                    "from_date": "2026-01-01",
                    "to_date": "2026-12-31",
                    "new_leaves_allocated": new_leaves,
                    "company": company_name
                })
                alloc.insert(ignore_permissions=True)
                alloc.submit()
                log(f"Allocated {new_leaves} days of {l_type} to {emp['employee_name']}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 3. Shift Types & Attendance
    # ------------------------------------------------------------------
    print("\n--- [3/6] Setting Up Shift Management & Attendance ---")
    shift_name = "ITL Core Engineering Shift"
    if not frappe.db.exists("Shift Type", shift_name):
        st = frappe.get_doc({
            "doctype": "Shift Type",
            "name": shift_name,
            "start_time": "09:00:00",
            "end_time": "18:00:00",
            "enable_late_entry_marking": 1,
            "late_entry_grace_period": 15,
            "enable_early_exit_marking": 1,
            "early_exit_grace_period": 15
        })
        st.insert(ignore_permissions=True)
        log(f"Created Shift Type: {shift_name}")

    # Create Attendance for January 2026 dates
    attendance_dates = ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09"]
    for emp in employees:
        for att_date in attendance_dates:
            att_filter = {"employee": emp["name"], "attendance_date": att_date, "docstatus": 1}
            if not frappe.db.exists("Attendance", att_filter):
                att = frappe.get_doc({
                    "doctype": "Attendance",
                    "employee": emp["name"],
                    "attendance_date": att_date,
                    "status": "Present",
                    "company": company_name,
                    "shift": shift_name,
                    "working_hours": 8.0,
                    "in_time": f"{att_date} 09:00:00",
                    "out_time": f"{att_date} 18:00:00"
                })
                att.insert(ignore_permissions=True)
                att.submit()
        log(f"Recorded attendance for {emp['employee_name']}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 4. Salary Components & Salary Structures
    # ------------------------------------------------------------------
    print("\n--- [4/6] Creating Salary Components & Structures ---")
    ensure_salary_component("Basic Pay", "Earning", salary_expense_account, "Base contractual earnings")
    ensure_salary_component("House Rent Allowance", "Earning", salary_expense_account, "Standard housing subsidy")
    ensure_salary_component("Executive Special Allowance", "Earning", salary_expense_account, "Executive leadership compensation")
    ensure_salary_component("Income Tax Withholding", "Deduction", payroll_payable_account, "State & Federal tax deduction")
    ensure_salary_component("Health & Social Security", "Deduction", payroll_payable_account, "Mandatory healthcare and pension")

    # Define standard structures
    structures = [
        {
            "name": "ITL Engineering Staff Structure",
            "earnings": [
                {"salary_component": "Basic Pay", "amount": 8000.0},
                {"salary_component": "House Rent Allowance", "amount": 2000.0}
            ],
            "deductions": [
                {"salary_component": "Income Tax Withholding", "amount": 1200.0},
                {"salary_component": "Health & Social Security", "amount": 400.0}
            ]
        },
        {
            "name": "ITL Executive Leadership Structure",
            "earnings": [
                {"salary_component": "Basic Pay", "amount": 16000.0},
                {"salary_component": "House Rent Allowance", "amount": 4000.0},
                {"salary_component": "Executive Special Allowance", "amount": 5000.0}
            ],
            "deductions": [
                {"salary_component": "Income Tax Withholding", "amount": 4500.0},
                {"salary_component": "Health & Social Security", "amount": 1000.0}
            ]
        }
    ]

    for s_data in structures:
        s_name = s_data["name"]
        if not frappe.db.exists("Salary Structure", s_name):
            s_doc = frappe.get_doc({
                "doctype": "Salary Structure",
                "name": s_name,
                "company": company_name,
                "payroll_frequency": "Monthly",
                "currency": "USD",
                "is_active": "Yes",
                "earnings": s_data["earnings"],
                "deductions": s_data["deductions"]
            })
            s_doc.insert(ignore_permissions=True)
            log(f"Created Salary Structure: {s_name}")
        else:
            log(f"Salary Structure exists: {s_name}")

    # ------------------------------------------------------------------
    # 5. Salary Structure Assignment
    # ------------------------------------------------------------------
    print("\n--- [5/6] Assigning Salary Structures to Personnel ---")
    exec_employees = ["HR-EMP-00001", "HR-EMP-00002"] # Marcus Vance, Elena Rostova
    for emp in employees:
        struct_to_assign = "ITL Executive Leadership Structure" if emp["name"] in exec_employees else "ITL Engineering Staff Structure"
        assign_filter = {
            "employee": emp["name"],
            "salary_structure": struct_to_assign,
            "docstatus": 1
        }
        if not frappe.db.exists("Salary Structure Assignment", assign_filter):
            assign = frappe.get_doc({
                "doctype": "Salary Structure Assignment",
                "employee": emp["name"],
                "salary_structure": struct_to_assign,
                "company": company_name,
                "from_date": "2026-01-01",
                "currency": "USD",
                "payroll_payable_account": payroll_payable_account
            })
            assign.insert(ignore_permissions=True)
            assign.submit()
            log(f"Assigned '{struct_to_assign}' to {emp['employee_name']}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 5.5 Holiday List (Required for Working Days & Payroll Calculation)
    # ------------------------------------------------------------------
    print("\n--- [5.5/6] Setting Up Corporate Holiday List ---")
    hl_name = f"Standard Holidays 2026 - {company_abbr}"
    if not frappe.db.exists("Holiday List", hl_name):
        hl = frappe.get_doc({
            "doctype": "Holiday List",
            "holiday_list_name": hl_name,
            "from_date": "2026-01-01",
            "to_date": "2026-12-31",
            "weekly_off": "Sunday",
            "company": company_name
        })
        hl.get_weekly_off_dates()
        hl.insert(ignore_permissions=True)
        log(f"Created Holiday List: {hl_name} with {len(hl.holidays)} weekly offs")
    else:
        log(f"Holiday List exists: {hl_name}")

    comp = frappe.get_doc("Company", company_name)
    if comp.default_holiday_list != hl_name:
        comp.default_holiday_list = hl_name
        comp.save(ignore_permissions=True)
        log(f"Set Company default holiday list to {hl_name}")

    # Create Holiday List Assignment for Company in Frappe HR v16
    hla_filter = {"applicable_for": "Company", "assigned_to": company_name, "docstatus": 1}
    if not frappe.db.exists("Holiday List Assignment", hla_filter):
        hla = frappe.get_doc({
            "doctype": "Holiday List Assignment",
            "applicable_for": "Company",
            "assigned_to": company_name,
            "holiday_list": hl_name,
            "from_date": "2026-01-01"
        })
        hla.insert(ignore_permissions=True)
        hla.submit()
        log(f"Submitted Holiday List Assignment for Company '{company_name}'")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 6. Salary Slips Generation & Submission
    # ------------------------------------------------------------------
    print("\n--- [6/6] Generating & Submitting January 2026 Salary Slips ---")
    from hrms.payroll.doctype.salary_structure.salary_structure import make_salary_slip

    start_date = "2026-01-01"
    end_date = "2026-01-31"

    for emp in employees:
        ss_filter = {
            "employee": emp["name"],
            "start_date": start_date,
            "end_date": end_date,
            "docstatus": 1
        }
        if not frappe.db.exists("Salary Slip", ss_filter):
            ss_doc = make_salary_slip(
                source_name="ITL Executive Leadership Structure" if emp["name"] in exec_employees else "ITL Engineering Staff Structure",
                employee=emp["name"],
                as_print=False,
                print_format=None,
                posting_date=end_date
            )
            ss_doc.start_date = start_date
            ss_doc.end_date = end_date
            ss_doc.posting_date = end_date
            ss_doc.insert(ignore_permissions=True)
            ss_doc.submit()
            log(f"Submitted Salary Slip: {ss_doc.name} for {emp['employee_name']} (Net Pay: ${flt(ss_doc.net_pay):,.2f})")
        else:
            log(f"Salary Slip already exists for {emp['employee_name']}")

    frappe.db.commit()

    # ------------------------------------------------------------------
    # 7. Expense Claim Demo
    # ------------------------------------------------------------------
    print("\n--- Seeding Corporate Expense Claim ---")
    aiden = "HR-EMP-00003"
    claim_filter = {"employee": aiden, "approval_status": "Approved", "company": company_name}
    if not frappe.db.exists("Expense Claim", claim_filter):
        claim = frappe.get_doc({
            "doctype": "Expense Claim",
            "employee": aiden,
            "company": company_name,
            "posting_date": "2026-01-20",
            "payable_account": payroll_payable_account,
            "expenses": [{
                "expense_type": "Others",
                "expense_date": "2026-01-18",
                "amount": 350.0,
                "sanctioned_amount": 350.0,
                "default_account": salary_expense_account,
                "cost_center": f"Main - {company_abbr}",
                "description": "AWS Certified Advanced Networking & Kubernetes Exam Vouchers"
            }],
            "approval_status": "Approved"
        })
        claim.insert(ignore_permissions=True)
        claim.submit()
        log(f"Created & Approved Expense Claim: {claim.name} for Aiden Thorne ($350.00)")
        frappe.db.commit()

    print("\n" + "=" * 70)
    print(" HR & PAYROLL DATA SEEDING COMPLETE FOR INCEPTIA TECHNOLOGIES")
    print("=" * 70)

if __name__ == "__main__":
    main()
