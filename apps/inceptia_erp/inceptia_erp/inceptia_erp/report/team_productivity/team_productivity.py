import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	company = filters.get("company") or frappe.defaults.get_user_default("Company")

	columns = [
		{"label": _("User / Assignee"), "fieldname": "user", "fieldtype": "Data", "width": 220},
		{"label": _("Total Tasks"), "fieldname": "total_tasks", "fieldtype": "Int", "width": 110},
		{"label": _("Completed"), "fieldname": "completed", "fieldtype": "Int", "width": 110},
		{"label": _("Working"), "fieldname": "working", "fieldtype": "Int", "width": 100},
		{"label": _("Overdue"), "fieldname": "overdue", "fieldtype": "Int", "width": 100},
		{"label": _("Completion %"), "fieldname": "completion_pct", "fieldtype": "Percent", "width": 120},
		{"label": _("Logged Hours"), "fieldname": "logged_hours", "fieldtype": "Float", "width": 120},
		{"label": _("Billable Hours"), "fieldname": "billable_hours", "fieldtype": "Float", "width": 120},
	]

	task_filters = {"company": company} if company else {}
	tasks = frappe.get_all("Task", filters=task_filters, fields=["name", "status", "_assign", "completed_by"])
	stats = {}

	for t in tasks:
		assignees = frappe.parse_json(t._assign) if t._assign else []
		if not assignees and t.completed_by:
			assignees = [t.completed_by]
		if not assignees:
			assignees = ["Unassigned"]
		for u in assignees:
			row = stats.setdefault(u, {"user": u, "total_tasks": 0, "completed": 0, "working": 0, "overdue": 0, "logged_hours": 0.0, "billable_hours": 0.0})
			row["total_tasks"] += 1
			if t.status == "Completed":
				row["completed"] += 1
			elif t.status == "Working":
				row["working"] += 1
			elif t.status == "Overdue":
				row["overdue"] += 1

	ts_filters = {"docstatus": 1}
	if company:
		ts_filters["company"] = company
	timesheets = frappe.get_all("Timesheet", filters=ts_filters, fields=["name", "employee", "total_hours", "total_billable_hours"])
	for ts in timesheets:
		emp_user = frappe.db.get_value("Employee", ts.employee, "user_id") or ts.employee or "Unassigned"
		row = stats.setdefault(emp_user, {"user": emp_user, "total_tasks": 0, "completed": 0, "working": 0, "overdue": 0, "logged_hours": 0.0, "billable_hours": 0.0})
		row["logged_hours"] += flt(ts.total_hours)
		row["billable_hours"] += flt(ts.total_billable_hours)

	data = []
	for r in stats.values():
		r["completion_pct"] = (r["completed"] / r["total_tasks"] * 100.0) if r["total_tasks"] else 0.0
		data.append(r)

	return columns, sorted(data, key=lambda x: x["total_tasks"], reverse=True)
