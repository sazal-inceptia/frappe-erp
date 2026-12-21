"""Script Report: Detailed Biometric Attendance Log."""

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Log ID"), "fieldname": "name", "fieldtype": "Link", "options": "Biometric Punch Log", "width": 135},
		{"label": _("Punch Time"), "fieldname": "punch_time", "fieldtype": "Datetime", "width": 160},
		{"label": _("Device"), "fieldname": "device", "fieldtype": "Link", "options": "Biometric Device", "width": 135},
		{"label": _("Serial Number"), "fieldname": "serial_number", "fieldtype": "Data", "width": 135},
		{"label": _("PIN"), "fieldname": "pin", "fieldtype": "Data", "width": 85},
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 130},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 160},
		{"label": _("Status"), "fieldname": "status_name", "fieldtype": "Data", "width": 110},
		{"label": _("Verify Mode"), "fieldname": "verify_name", "fieldtype": "Data", "width": 130},
		{"label": _("Sync Status"), "fieldname": "sync_status", "fieldtype": "Data", "width": 115},
		{"label": _("Checkin"), "fieldname": "employee_checkin", "fieldtype": "Link", "options": "Employee Checkin", "width": 150},
	]

	conditions = []
	values = {}
	if filters.get("from_date"):
		conditions.append("punch_time >= %(from_date)s")
		values["from_date"] = f"{filters['from_date']} 00:00:00"
	if filters.get("to_date"):
		conditions.append("punch_time <= %(to_date)s")
		values["to_date"] = f"{filters['to_date']} 23:59:59"
	if filters.get("device"):
		conditions.append("device = %(device)s")
		values["device"] = filters["device"]
	if filters.get("employee"):
		conditions.append("employee = %(employee)s")
		values["employee"] = filters["employee"]
	if filters.get("sync_status"):
		conditions.append("sync_status = %(sync_status)s")
		values["sync_status"] = filters["sync_status"]

	where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
	data = frappe.db.sql(
		f"""
		SELECT
			name, punch_time, device, serial_number, pin,
			employee, employee_name, status_name, verify_name,
			sync_status, employee_checkin
		FROM `tabBiometric Punch Log`
		{where_clause}
		ORDER BY punch_time DESC
		LIMIT 500
		""",
		values,
		as_dict=True,
	)
	return columns, data
