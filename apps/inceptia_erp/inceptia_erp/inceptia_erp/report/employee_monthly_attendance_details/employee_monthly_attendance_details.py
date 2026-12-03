"""Script Report: Day-by-Day Monthly Attendance & Late Details per Employee."""

from datetime import datetime, timedelta

import frappe
from frappe import _
from frappe.utils import add_days, get_first_day, getdate, nowdate


def _to_seconds(val) -> int:
	if isinstance(val, timedelta):
		return int(val.total_seconds())
	if hasattr(val, "hour"):
		return val.hour * 3600 + val.minute * 60 + val.second
	parts = str(val).split(":")
	h = int(parts[0])
	m = int(parts[1]) if len(parts) > 1 else 0
	s = int(float(parts[2])) if len(parts) > 2 else 0
	return h * 3600 + m * 60 + s


def _fmt_hm(total_m: int) -> str:
	if total_m <= 0:
		return "0m"
	hrs, mins = divmod(total_m, 60)
	return f"{hrs}h {mins}m" if hrs else f"{mins}m"


def execute(filters=None):
	filters = filters or {}
	from_date = filters.get("from_date") or str(get_first_day(nowdate()))
	to_date = filters.get("to_date") or nowdate()
	employee_filter = filters.get("employee")

	columns = [
		{"label": _("Date"), "fieldname": "attendance_date", "fieldtype": "Date", "width": 105},
		{"label": _("Day"), "fieldname": "day_name", "fieldtype": "Data", "width": 75},
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 125},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 155},
		{"label": _("Shift Start"), "fieldname": "shift_start", "fieldtype": "Data", "width": 90},
		{"label": _("First Entry"), "fieldname": "first_entry", "fieldtype": "Data", "width": 95},
		{"label": _("Last Exit"), "fieldname": "last_exit", "fieldtype": "Data", "width": 95},
		{"label": _("Working Hours"), "fieldname": "working_hours", "fieldtype": "Data", "width": 110},
		{"label": _("Late By"), "fieldname": "late_by", "fieldtype": "Data", "width": 90},
		{"label": _("Late (Mins)"), "fieldname": "late_minutes", "fieldtype": "Int", "width": 95},
		{"label": _("Early Exit"), "fieldname": "early_exit", "fieldtype": "Check", "width": 85},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 105},
	]

	emp_filters = {"status": "Active"}
	if employee_filter:
		emp_filters["name"] = employee_filter
	employees = frappe.get_all(
		"Employee",
		filters=emp_filters,
		fields=["name", "employee_name", "default_shift"],
		order_by="employee_name asc",
	)
	if not employees:
		return columns, [], None, None, []

	emp_names = [e.name for e in employees]
	shift_starts = {}
	for e in employees:
		s = e.get("default_shift")
		if s and s not in shift_starts:
			shift_starts[s] = frappe.db.get_value("Shift Type", s, "start_time") or "09:00:00"

	att_rows = frappe.get_all(
		"Attendance",
		filters={
			"docstatus": 1,
			"employee": ["in", emp_names],
			"attendance_date": ["between", [from_date, to_date]],
		},
		fields=["employee", "attendance_date", "status", "early_exit", "in_time", "out_time"],
	)
	att_map = {(r.employee, str(r.attendance_date)): r for r in att_rows}

	punch_rows = frappe.db.sql(
		"""
		SELECT
			DATE(punch_time) AS attendance_date,
			employee,
			MIN(punch_time) AS first_punch,
			MAX(punch_time) AS last_punch,
			COUNT(*) AS punch_count
		FROM `tabBiometric Punch Log`
		WHERE employee IN %(emps)s
		  AND punch_time BETWEEN %(from_dt)s AND %(to_dt)s
		GROUP BY DATE(punch_time), employee
		""",
		{
			"emps": tuple(emp_names),
			"from_dt": f"{from_date} 00:00:00",
			"to_dt": f"{to_date} 23:59:59",
		},
		as_dict=True,
	)
	punch_map = {(r.employee, str(r.attendance_date)): r for r in punch_rows}

	start_d = getdate(from_date)
	end_d = getdate(to_date)
	dates = []
	cur = start_d
	while cur <= end_d:
		dates.append(cur)
		cur = add_days(cur, 1)
	dates.reverse()

	data = []
	total_late_mins = 0
	late_days_count = 0
	present_count = 0
	absent_count = 0

	for emp in employees:
		shift_sec = _to_seconds(shift_starts.get(emp.default_shift, "09:00:00"))
		shift_str = f"{shift_sec // 3600:02d}:{(shift_sec % 3600) // 60:02d}:{shift_sec % 60:02d}"

		for d in dates:
			d_str = str(d)
			punch = punch_map.get((emp.name, d_str))
			att = att_map.get((emp.name, d_str))

			if not punch and not att:
				continue

			first_entry = "-"
			last_exit = "-"
			work_hm = "-"
			late_mins = 0

			if punch:
				first_dt = punch.first_punch if isinstance(punch.first_punch, datetime) else datetime.strptime(str(punch.first_punch), "%Y-%m-%d %H:%M:%S")
				last_dt = punch.last_punch if isinstance(punch.last_punch, datetime) else datetime.strptime(str(punch.last_punch), "%Y-%m-%d %H:%M:%S")
				first_entry = first_dt.strftime("%H:%M:%S")
				entry_sec = first_dt.hour * 3600 + first_dt.minute * 60 + first_dt.second
				late_mins = max(0, (entry_sec - shift_sec) // 60)
				if punch.punch_count > 1:
					last_exit = last_dt.strftime("%H:%M:%S")
					work_mins = max(0, int((last_dt - first_dt).total_seconds() // 60))
					work_hm = _fmt_hm(work_mins)

			status = att.status if att else ("Late" if late_mins > 0 else "Present")
			if status in ("Present", "Half Day"):
				present_count += 1
			elif status == "Absent":
				absent_count += 1
			if late_mins > 0:
				late_days_count += 1
				total_late_mins += late_mins

			data.append(
				{
					"attendance_date": d_str,
					"day_name": d.strftime("%a"),
					"employee": emp.name,
					"employee_name": emp.employee_name,
					"shift_start": shift_str,
					"first_entry": first_entry,
					"last_exit": last_exit,
					"working_hours": work_hm,
					"late_by": _fmt_hm(late_mins) if late_mins > 0 else ("On Time" if punch else "-"),
					"late_minutes": late_mins,
					"early_exit": int(att.early_exit or 0) if att else 0,
					"status": status,
				}
			)

	report_summary = [
		{"value": present_count, "label": _("Present Days"), "datatype": "Int", "indicator": "Green"},
		{"value": absent_count, "label": _("Absent Days"), "datatype": "Int", "indicator": "Red"},
		{"value": late_days_count, "label": _("Late Days"), "datatype": "Int", "indicator": "Orange"},
		{"value": _fmt_hm(total_late_mins), "label": _("Total Late Duration"), "datatype": "Data", "indicator": "Orange"},
	]

	return columns, data, None, None, report_summary
