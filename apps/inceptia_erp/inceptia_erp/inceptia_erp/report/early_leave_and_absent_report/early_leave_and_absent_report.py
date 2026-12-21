"""Script Report: Early Leave, Late Entry, and Absent Report."""

import frappe
from frappe import _
from frappe.utils import get_first_day, nowdate


def execute(filters=None):
	filters = filters or {}
	from_date = filters.get("from_date") or str(get_first_day(nowdate()))
	to_date = filters.get("to_date") or nowdate()

	columns = [
		{"label": _("Date"), "fieldname": "attendance_date", "fieldtype": "Date", "width": 110},
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 130},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 170},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 140},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("Shift"), "fieldname": "shift", "fieldtype": "Link", "options": "Shift Type", "width": 120},
		{"label": _("In Time"), "fieldname": "in_time", "fieldtype": "Datetime", "width": 155},
		{"label": _("Out Time"), "fieldname": "out_time", "fieldtype": "Datetime", "width": 155},
		{"label": _("Late Entry"), "fieldname": "late_entry", "fieldtype": "Check", "width": 90},
		{"label": _("Early Exit"), "fieldname": "early_exit", "fieldtype": "Check", "width": 90},
	]

	conditions = [
		"docstatus = 1",
		"attendance_date BETWEEN %(from_date)s AND %(to_date)s",
		"(status = 'Absent' OR COALESCE(early_exit, 0) = 1 OR COALESCE(late_entry, 0) = 1)",
	]
	values = {"from_date": from_date, "to_date": to_date}
	if filters.get("department"):
		conditions.append("department = %(department)s")
		values["department"] = filters["department"]

	where_clause = " AND ".join(conditions)
	data = frappe.db.sql(
		f"""
		SELECT
			attendance_date, employee, employee_name, department,
			status, shift, in_time, out_time, late_entry, early_exit
		FROM `tabAttendance`
		WHERE {where_clause}
		ORDER BY attendance_date DESC, employee_name ASC
		""",
		values,
		as_dict=True,
	)
	return columns, data
