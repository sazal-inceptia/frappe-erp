import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	company = filters.get("company") or frappe.defaults.get_user_default("Company")

	columns = [
		{"label": _("Project"), "fieldname": "project", "fieldtype": "Link", "options": "Project", "width": 130},
		{"label": _("Project Name"), "fieldname": "project_name", "fieldtype": "Data", "width": 220},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("Progress %"), "fieldname": "percent_complete", "fieldtype": "Percent", "width": 100},
		{"label": _("Tasks"), "fieldname": "task_count", "fieldtype": "Int", "width": 80},
		{"label": _("Logged Hours"), "fieldname": "logged_hours", "fieldtype": "Float", "width": 110},
		{"label": _("Est. Costing"), "fieldname": "estimated_costing", "fieldtype": "Currency", "width": 130},
		{"label": _("Actual Cost"), "fieldname": "actual_cost", "fieldtype": "Currency", "width": 130},
	]

	p_filters = {"company": company} if company else {}
	projects = frappe.get_all(
		"Project",
		filters=p_filters,
		fields=["name", "project_name", "status", "percent_complete", "estimated_costing", "total_costing_amount", "total_expense_claim", "total_purchase_cost", "actual_time"],
	)
	data = []
	for p in projects:
		task_count = frappe.db.count("Task", {"project": p.name})
		actual_cost = flt(p.total_costing_amount) + flt(p.total_expense_claim) + flt(p.total_purchase_cost)
		data.append({
			"project": p.name,
			"project_name": p.project_name,
			"status": p.status,
			"percent_complete": flt(p.percent_complete),
			"task_count": task_count,
			"logged_hours": flt(p.actual_time),
			"estimated_costing": flt(p.estimated_costing),
			"actual_cost": actual_cost,
		})
	return columns, data
