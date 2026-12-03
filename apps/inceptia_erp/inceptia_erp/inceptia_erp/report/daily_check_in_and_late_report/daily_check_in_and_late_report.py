"""Script Report: Daily First Entry, Last Exit, and Late Duration per Employee."""

from datetime import datetime, timedelta

import frappe
from frappe import _
from frappe.utils import get_first_day, nowdate


def _to_seconds(val) -> int:
	"""Convert timedelta / time / HH:MM:SS string to seconds since midnight."""
	if isinstance(val, timedelta):
		return int(val.total_seconds())
	if hasattr(val, "hour"):
		return val.hour * 3600 + val.minute * 60 + val.second
	parts = str(val).split(":")
	h = int(parts[0])
	m = int(parts[1]) if len(parts) > 1 else 0
	s = int(float(parts[2])) if len(parts) > 2 else 0
	return h * 3600 + m * 60 + s


def _format_late(minutes: int) -> str:
	if minutes <= 0:
		return "On Time"
	hrs, mins = divmod(minutes, 60)
	return f"{hrs}h {mins}m" if hrs else f"{mins}m"


def execute(filters=None):
	filters = filters or {}
	from_date = filters.get("from_date") or str(get_first_day(nowdate()))
	to_date = filters.get("to_date") or nowdate()

	columns = [
		{"label": _("Date"), "fieldname": "attendance_date", "fieldtype": "Date", "width": 110},
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 130},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 165},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 150},
		{"label": _("Shift Start"), "fieldname": "shift_start", "fieldtype": "Data", "width": 95},
		{"label": _("First Entry"), "fieldname": "first_entry", "fieldtype": "Data", "width": 105},
		{"label": _("Last Exit"), "fieldname": "last_exit", "fieldtype": "Data", "width": 105},
		{"label": _("Late By"), "fieldname": "late_by", "fieldtype": "Data", "width": 95},
		{"label": _("Late (Mins)"), "fieldname": "late_minutes", "fieldtype": "Int", "width": 95},
		{"label": _("Status"), "fieldname": "punctuality_status", "fieldtype": "Data", "width": 95},
	]

	conditions = [
		"b.employee IS NOT NULL",
		"b.punch_time BETWEEN %(from_dt)s AND %(to_dt)s",
	]
	values = {
		"from_dt": f"{from_date} 00:00:00",
		"to_dt": f"{to_date} 23:59:59",
	}
	if filters.get("employee"):
		conditions.append("b.employee = %(employee)s")
		values["employee"] = filters["employee"]
	if filters.get("department"):
		conditions.append("e.department = %(department)s")
		values["department"] = filters["department"]

	where_clause = " AND ".join(conditions)
	rows = frappe.db.sql(
		f"""
		SELECT
			DATE(b.punch_time) AS attendance_date,
			b.employee,
			COALESCE(e.employee_name, b.employee_name) AS employee_name,
			e.department,
			e.default_shift,
			MIN(b.punch_time) AS first_punch,
			MAX(b.punch_time) AS last_punch,
			COUNT(*) AS punch_count
		FROM `tabBiometric Punch Log` b
		LEFT JOIN `tabEmployee` e ON e.name = b.employee
		WHERE {where_clause}
		GROUP BY DATE(b.punch_time), b.employee, COALESCE(e.employee_name, b.employee_name), e.department, e.default_shift
		ORDER BY attendance_date DESC, first_punch DESC
		""",
		values,
		as_dict=True,
	)

	shift_starts = {}
	data = []
	for r in rows:
		shift_name = r.get("default_shift")
		if shift_name and shift_name not in shift_starts:
			shift_starts[shift_name] = frappe.db.get_value(
				"Shift Type", shift_name, "start_time"
			) or "09:00:00"
		shift_start_val = shift_starts.get(shift_name, "09:00:00")
		shift_sec = _to_seconds(shift_start_val)
		shift_str = f"{shift_sec // 3600:02d}:{(shift_sec % 3600) // 60:02d}:{shift_sec % 60:02d}"

		first_dt = r.first_punch if isinstance(r.first_punch, datetime) else datetime.strptime(str(r.first_punch), "%Y-%m-%d %H:%M:%S")
		last_dt = r.last_punch if isinstance(r.last_punch, datetime) else datetime.strptime(str(r.last_punch), "%Y-%m-%d %H:%M:%S")

		entry_sec = first_dt.hour * 3600 + first_dt.minute * 60 + first_dt.second
		late_mins = max(0, (entry_sec - shift_sec) // 60)

		data.append(
			{
				"attendance_date": r.attendance_date,
				"employee": r.employee,
				"employee_name": r.employee_name,
				"department": r.department,
				"shift_start": shift_str,
				"first_entry": first_dt.strftime("%H:%M:%S"),
				"last_exit": last_dt.strftime("%H:%M:%S") if r.punch_count > 1 else "-",
				"late_by": _format_late(late_mins),
				"late_minutes": late_mins,
				"punctuality_status": "Late" if late_mins > 0 else "On Time",
			}
		)

	return columns, data
