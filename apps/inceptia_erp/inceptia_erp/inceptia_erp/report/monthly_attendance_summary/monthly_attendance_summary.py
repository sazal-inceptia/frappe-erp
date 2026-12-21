"""Script Report: Monthly Attendance & Late Summary with per-date breakdown."""

from datetime import datetime, timedelta

import frappe
from frappe import _
from frappe.utils import get_first_day, get_last_day, nowdate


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
	to_date = filters.get("to_date") or str(get_last_day(nowdate()))

	columns = [
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 125},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 155},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 140},
		{"label": _("Present"), "fieldname": "present_days", "fieldtype": "Int", "width": 80},
		{"label": _("Absent"), "fieldname": "absent_days", "fieldtype": "Int", "width": 80},
		{"label": _("Half Day"), "fieldname": "half_days", "fieldtype": "Int", "width": 85},
		{"label": _("On Leave"), "fieldname": "leave_days", "fieldtype": "Int", "width": 85},
		{"label": _("Early Exits"), "fieldname": "early_exits", "fieldtype": "Int", "width": 90},
		{"label": _("Late Days"), "fieldname": "late_days", "fieldtype": "Int", "width": 90},
		{"label": _("Total Late"), "fieldname": "total_late_hm", "fieldtype": "Data", "width": 95},
		{"label": _("Total Late (Mins)"), "fieldname": "total_late_minutes", "fieldtype": "Int", "width": 120},
		{"label": _("Avg Late"), "fieldname": "avg_late_hm", "fieldtype": "Data", "width": 85},
		{"label": _("Max Late"), "fieldname": "max_late_hm", "fieldtype": "Data", "width": 85},
		{"label": _("Late Breakdown (Date & Mins)"), "fieldname": "late_dates_text", "fieldtype": "Data", "width": 240},
		{"label": _("Details"), "fieldname": "details_link", "fieldtype": "HTML", "width": 110},
	]

	att_conditions = ["a.docstatus = 1", "a.attendance_date BETWEEN %(from_date)s AND %(to_date)s"]
	values = {
		"from_date": from_date,
		"to_date": to_date,
		"from_dt": f"{from_date} 00:00:00",
		"to_dt": f"{to_date} 23:59:59",
	}
	if filters.get("department"):
		att_conditions.append("a.department = %(department)s")
		values["department"] = filters["department"]

	att_rows = frappe.db.sql(
		f"""
		SELECT
			a.employee,
			a.employee_name,
			a.department,
			SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_days,
			SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_days,
			SUM(CASE WHEN a.status = 'Half Day' THEN 1 ELSE 0 END) AS half_days,
			SUM(CASE WHEN a.status = 'On Leave' THEN 1 ELSE 0 END) AS leave_days,
			SUM(CASE WHEN COALESCE(a.early_exit, 0) = 1 THEN 1 ELSE 0 END) AS early_exits
		FROM `tabAttendance` a
		WHERE {' AND '.join(att_conditions)}
		GROUP BY a.employee, a.employee_name, a.department
		""",
		values,
		as_dict=True,
	)

	punch_conditions = ["b.employee IS NOT NULL", "b.punch_time BETWEEN %(from_dt)s AND %(to_dt)s"]
	if filters.get("department"):
		punch_conditions.append("e.department = %(department)s")

	punch_rows = frappe.db.sql(
		f"""
		SELECT
			DATE(b.punch_time) AS attendance_date,
			b.employee,
			COALESCE(e.employee_name, b.employee_name) AS employee_name,
			e.department,
			e.default_shift,
			MIN(b.punch_time) AS first_punch
		FROM `tabBiometric Punch Log` b
		LEFT JOIN `tabEmployee` e ON e.name = b.employee
		WHERE {' AND '.join(punch_conditions)}
		GROUP BY DATE(b.punch_time), b.employee, COALESCE(e.employee_name, b.employee_name), e.department, e.default_shift
		ORDER BY attendance_date DESC
		""",
		values,
		as_dict=True,
	)

	merged = {}
	for row in att_rows:
		merged[row.employee] = {
			"employee": row.employee,
			"employee_name": row.employee_name,
			"department": row.department,
			"present_days": int(row.present_days or 0),
			"absent_days": int(row.absent_days or 0),
			"half_days": int(row.half_days or 0),
			"leave_days": int(row.leave_days or 0),
			"early_exits": int(row.early_exits or 0),
			"_late_items": [],
		}

	shift_starts = {}
	for p in punch_rows:
		emp = p.employee
		if emp not in merged:
			merged[emp] = {
				"employee": emp,
				"employee_name": p.employee_name,
				"department": p.department,
				"present_days": 0,
				"absent_days": 0,
				"half_days": 0,
				"leave_days": 0,
				"early_exits": 0,
				"_late_items": [],
			}
		shift_name = p.get("default_shift")
		if shift_name and shift_name not in shift_starts:
			shift_starts[shift_name] = frappe.db.get_value(
				"Shift Type", shift_name, "start_time"
			) or "09:00:00"
		shift_sec = _to_seconds(shift_starts.get(shift_name, "09:00:00"))
		first_dt = p.first_punch if isinstance(p.first_punch, datetime) else datetime.strptime(str(p.first_punch), "%Y-%m-%d %H:%M:%S")
		entry_sec = first_dt.hour * 3600 + first_dt.minute * 60 + first_dt.second
		late_mins = max(0, (entry_sec - shift_sec) // 60)
		if late_mins > 0:
			merged[emp]["_late_items"].append((first_dt, late_mins))

	data = []
	for bucket in sorted(merged.values(), key=lambda x: (x.get("employee_name") or "").lower()):
		late_items = sorted(bucket.pop("_late_items"), key=lambda x: x[0], reverse=True)
		total_mins = sum(m for _, m in late_items)
		late_days = len(late_items)
		avg_mins = int(round(total_mins / late_days)) if late_days else 0
		max_mins = max((m for _, m in late_items), default=0)
		pills = [f"{dt.strftime('%d %b')} ({m}m)" for dt, m in late_items]
		emp_id = bucket["employee"]
		details_url = (
			f"/desk/query-report/Employee%20Monthly%20Attendance%20Details"
			f"?employee={emp_id}&from_date={from_date}&to_date={to_date}"
		)

		bucket.update(
			{
				"late_days": late_days,
				"total_late_hm": _fmt_hm(total_mins),
				"total_late_minutes": total_mins,
				"avg_late_hm": _fmt_hm(avg_mins),
				"max_late_hm": _fmt_hm(max_mins),
				"late_dates_text": ", ".join(pills) if pills else "-",
				"details_link": f'<a href="{details_url}" class="btn btn-xs btn-default">View Details</a>',
			}
		)
		data.append(bucket)

	return columns, data
