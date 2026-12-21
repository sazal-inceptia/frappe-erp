import frappe
from frappe import _
from frappe.utils import flt


def execute_account_book(filters, account_type):
	filters = frappe._dict(filters or {})
	company = filters.get("company") or frappe.defaults.get_user_default("Company")
	from_date = filters.get("from_date") or "2026-01-01"
	to_date = filters.get("to_date") or "2026-12-31"
	account = filters.get("account")

	columns = [
		{"label": _("Posting Date"), "fieldname": "posting_date", "fieldtype": "Date", "width": 110},
		{"label": _("Account"), "fieldname": "account", "fieldtype": "Link", "options": "Account", "width": 200},
		{"label": _("Voucher Type"), "fieldname": "voucher_type", "fieldtype": "Data", "width": 140},
		{"label": _("Voucher No"), "fieldname": "voucher_no", "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 170},
		{"label": _("Party"), "fieldname": "party", "fieldtype": "Data", "width": 180},
		{"label": _("Debit (Receipt)"), "fieldname": "debit", "fieldtype": "Currency", "width": 140},
		{"label": _("Credit (Payment)"), "fieldname": "credit", "fieldtype": "Currency", "width": 140},
		{"label": _("Running Balance"), "fieldname": "balance", "fieldtype": "Currency", "width": 150},
		{"label": _("Remarks"), "fieldname": "remarks", "fieldtype": "Data", "width": 240},
	]

	acc_filters = {"company": company, "account_type": account_type, "is_group": 0}
	if account:
		acc_filters["name"] = account
	accounts = frappe.get_all("Account", filters=acc_filters, pluck="name")
	if not accounts:
		return columns, []

	gle = frappe.qb.DocType("GL Entry")
	opening_rows = (
		frappe.qb.from_(gle)
		.select((gle.debit - gle.credit).as_("net"))
		.where(
			(gle.company == company)
			& (gle.account.isin(accounts))
			& (gle.is_cancelled == 0)
			& (gle.posting_date < from_date)
		)
	).run(as_dict=True)
	running = sum(flt(r.net) for r in opening_rows)

	data = [
		{
			"posting_date": from_date,
			"account": account or f"All {account_type} Accounts",
			"voucher_type": "",
			"voucher_no": "",
			"party": "Opening Balance",
			"debit": running if running > 0 else 0.0,
			"credit": abs(running) if running < 0 else 0.0,
			"balance": running,
			"remarks": "Opening Balance",
		}
	]

	entries = (
		frappe.qb.from_(gle)
		.select(
			gle.posting_date,
			gle.account,
			gle.voucher_type,
			gle.voucher_no,
			gle.party,
			gle.against,
			gle.debit,
			gle.credit,
			gle.remarks,
		)
		.where(
			(gle.company == company)
			& (gle.account.isin(accounts))
			& (gle.is_cancelled == 0)
			& (gle.posting_date >= from_date)
			& (gle.posting_date <= to_date)
		)
		.orderby(gle.posting_date, gle.creation)
	).run(as_dict=True)

	for row in entries:
		running += flt(row.debit) - flt(row.credit)
		data.append(
			{
				"posting_date": row.posting_date,
				"account": row.account,
				"voucher_type": row.voucher_type,
				"voucher_no": row.voucher_no,
				"party": row.party or row.against or "",
				"debit": flt(row.debit),
				"credit": flt(row.credit),
				"balance": running,
				"remarks": row.remarks or "",
			}
		)

	return columns, data
