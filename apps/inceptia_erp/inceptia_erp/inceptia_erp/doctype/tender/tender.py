"""Controller and 1-click ERP conversions for Tender DocType."""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, flt, nowdate


class Tender(Document):
	def validate(self):
		self._sync_workflow_status()
		self._calculate_boq_totals()
		self._rank_vendor_bids()
		self._validate_submission_checklist()

	def _sync_workflow_status(self):
		state = self.get("workflow_state")
		if not state:
			return
		state_to_status = {
			"Draft": "Draft",
			"Technical Review": "Preparing",
			"Approved to Bid": "Preparing",
			"Submitted": "Submitted",
			"Won / Awarded": "Won / Awarded",
			"Lost": "Lost",
		}
		if state in state_to_status:
			self.status = state_to_status[state]

	def _calculate_boq_totals(self):
		total_quoted = 0.0
		for row in self.get("boq_items") or []:
			rate = flt(row.quoted_rate) or flt(row.estimated_rate)
			row.amount = flt(row.qty) * rate
			total_quoted += row.amount
		if total_quoted:
			self.quoted_value = total_quoted

	def _rank_vendor_bids(self):
		if self.tender_type != "Buying (Vendor Tender)" or not self.get("vendor_bids"):
			return

		qualified = [b for b in self.vendor_bids if b.is_technically_qualified]
		qualified.sort(key=lambda b: (flt(b.quoted_amount), -flt(b.technical_score)))

		for idx, bid in enumerate(qualified, start=1):
			bid.rank = idx

		for bid in self.vendor_bids:
			if not bid.is_technically_qualified:
				bid.rank = 0
			if bid.is_selected and not self.awarded_supplier:
				self.awarded_supplier = bid.supplier

	def _validate_submission_checklist(self):
		if self.status in ("Submitted", "Won / Awarded"):
			pending_mandatory = [
				d.document_name
				for d in (self.get("document_checklist") or [])
				if d.is_mandatory and d.status == "Pending"
			]
			if pending_mandatory:
				frappe.throw(
					_("Mandatory tender documents still Pending: {0}").format(", ".join(pending_mandatory))
				)


@frappe.whitelist()
def create_quotation_from_tender(tender_name: str) -> str:
	"""Convert a Selling Tender into an ERPNext Quotation."""
	tender = frappe.get_doc("Tender", tender_name)
	if tender.tender_type != "Selling (Bid Participation)":
		frappe.throw(_("Quotation can only be created for Selling tenders."))
	if not tender.customer:
		frappe.throw(_("Please select a Customer / Procuring Entity first."))
	if not tender.boq_items:
		frappe.throw(_("Please add at least one BOQ item before creating a Quotation."))

	qtn = frappe.get_doc(
		{
			"doctype": "Quotation",
			"quotation_to": "Customer",
			"party_name": tender.customer,
			"company": tender.company,
			"currency": tender.currency or "USD",
			"transaction_date": nowdate(),
			"valid_till": add_days(nowdate(), 30),
			"items": [
				{
					"item_code": row.item_code,
					"qty": flt(row.qty) or 1,
					"rate": flt(row.quoted_rate) or flt(row.estimated_rate) or 0,
					"uom": row.uom,
					"description": row.description or row.item_name,
				}
				for row in tender.boq_items
			],
		}
	)
	qtn.insert(ignore_permissions=True)
	return qtn.name


@frappe.whitelist()
def create_sales_order_from_tender(tender_name: str) -> str:
	"""Convert a won Selling Tender into an ERPNext Sales Order."""
	tender = frappe.get_doc("Tender", tender_name)
	if tender.tender_type != "Selling (Bid Participation)":
		frappe.throw(_("Sales Order can only be created for Selling tenders."))
	if not tender.customer:
		frappe.throw(_("Please select a Customer / Procuring Entity first."))
	if not tender.boq_items:
		frappe.throw(_("Please add at least one BOQ item before creating a Sales Order."))

	so = frappe.get_doc(
		{
			"doctype": "Sales Order",
			"customer": tender.customer,
			"company": tender.company,
			"currency": tender.currency or "USD",
			"transaction_date": nowdate(),
			"delivery_date": add_days(nowdate(), 14),
			"po_no": tender.tender_reference,
			"items": [
				{
					"item_code": row.item_code,
					"qty": flt(row.qty) or 1,
					"rate": flt(row.quoted_rate) or flt(row.estimated_rate) or 0,
					"uom": row.uom,
					"description": row.description or row.item_name,
				}
				for row in tender.boq_items
			],
		}
	)
	so.insert(ignore_permissions=True)
	return so.name


@frappe.whitelist()
def create_purchase_order_from_tender(tender_name: str) -> str:
	"""Convert an awarded Buying Tender into an ERPNext Purchase Order."""
	tender = frappe.get_doc("Tender", tender_name)
	if tender.tender_type != "Buying (Vendor Tender)":
		frappe.throw(_("Purchase Order can only be created for Buying tenders."))

	supplier = tender.awarded_supplier
	if not supplier:
		selected = [b.supplier for b in (tender.vendor_bids or []) if b.is_selected]
		supplier = selected[0] if selected else None
	if not supplier:
		frappe.throw(_("Please select an Awarded Supplier before creating a Purchase Order."))
	if not tender.boq_items:
		frappe.throw(_("Please add at least one BOQ item before creating a Purchase Order."))

	po = frappe.get_doc(
		{
			"doctype": "Purchase Order",
			"supplier": supplier,
			"company": tender.company,
			"currency": tender.currency or "USD",
			"transaction_date": nowdate(),
			"schedule_date": add_days(nowdate(), 14),
			"items": [
				{
					"item_code": row.item_code,
					"qty": flt(row.qty) or 1,
					"rate": flt(row.quoted_rate) or flt(row.estimated_rate) or 0,
					"uom": row.uom,
					"description": row.description or row.item_name,
				}
				for row in tender.boq_items
			],
		}
	)
	po.insert(ignore_permissions=True)
	return po.name


@frappe.whitelist()
def create_project_from_tender(tender_name: str) -> str:
	"""Create an ERPNext Project from a Selling Tender."""
	tender = frappe.get_doc("Tender", tender_name)
	if tender.tender_type != "Selling (Bid Participation)":
		frappe.throw(_("Project can only be created for Selling tenders."))
	if not tender.customer:
		frappe.throw(_("Please select a Customer / Procuring Entity first."))

	existing = frappe.db.get_value(
		"Project",
		{"project_name": tender.tender_title, "company": tender.company},
		"name",
	)
	if existing:
		return existing

	project = frappe.get_doc(
		{
			"doctype": "Project",
			"project_name": tender.tender_title,
			"company": tender.company,
			"customer": tender.customer,
			"expected_start_date": nowdate(),
			"estimated_costing": flt(tender.quoted_value) or flt(tender.estimated_value) or 0,
			"notes": f"Created from Tender {tender.name} (Ref: {tender.tender_reference or tender.name})",
		}
	)
	project.insert(ignore_permissions=True)
	return project.name


@frappe.whitelist()
def create_security_payment_entry(tender_name: str) -> str:
	"""Create a draft Payment Entry for active Tender Security Deposits (EMD / PG / BG)."""
	tender = frappe.get_doc("Tender", tender_name)
	active_deposits = [
		d for d in (tender.get("security_deposits") or []) if flt(d.amount) > 0 and d.release_status == "Active"
	]
	if not active_deposits:
		frappe.throw(_("No active Tender Security Deposit with amount > 0 found."))

	total_amount = sum(flt(d.amount) for d in active_deposits)
	first = active_deposits[0]
	company = tender.company or frappe.defaults.get_user_default("Company")
	bank_account = frappe.db.get_value(
		"Company", company, "default_bank_account"
	) or frappe.db.get_value("Company", company, "default_cash_account")

	if tender.tender_type == "Selling (Bid Participation)":
		if not tender.customer:
			frappe.throw(_("Please select a Customer first to record EMD / Bid Security payment."))
		party_type = "Customer"
		party = tender.customer
		payment_type = "Pay"
		party_account = frappe.db.get_value("Company", company, "default_receivable_account")
	else:
		supplier = tender.awarded_supplier
		if not supplier:
			frappe.throw(_("Please select an Awarded Supplier first to record vendor security."))
		party_type = "Supplier"
		party = supplier
		payment_type = "Receive"
		party_account = frappe.db.get_value("Company", company, "default_payable_account")

	if not bank_account or not party_account:
		frappe.throw(_("Please configure default Bank and Receivable/Payable accounts on Company {0}.").format(company))

	pe = frappe.get_doc(
		{
			"doctype": "Payment Entry",
			"payment_type": payment_type,
			"company": company,
			"posting_date": nowdate(),
			"party_type": party_type,
			"party": party,
			"paid_from": bank_account if payment_type == "Pay" else party_account,
			"paid_to": party_account if payment_type == "Pay" else bank_account,
			"paid_amount": total_amount,
			"received_amount": total_amount,
			"reference_no": first.instrument_no or tender.tender_reference or tender.name,
			"reference_date": first.issue_date or nowdate(),
			"remarks": f"{first.security_type} for Tender {tender.name} ({tender.tender_title})",
		}
	)
	pe.insert(ignore_permissions=True)
	return pe.name


def _create_daily_tender_notification(user: str, tender_name: str, subject: str, message: str) -> bool:
	"""Insert a Notification Log for Tender alerts once per day per subject."""
	if not user or user == "Guest":
		user = "Administrator"
	already_sent = frappe.db.exists(
		"Notification Log",
		{
			"for_user": user,
			"document_type": "Tender",
			"document_name": tender_name,
			"subject": subject,
			"creation": (">=", nowdate()),
		},
	)
	if already_sent:
		return False

	frappe.get_doc(
		{
			"doctype": "Notification Log",
			"subject": subject,
			"email_content": message,
			"for_user": user,
			"type": "Alert",
			"document_type": "Tender",
			"document_name": tender_name,
		}
	).insert(ignore_permissions=True)
	return True


def send_tender_expiry_and_deadline_alerts() -> dict:
	"""Daily scheduler job to alert bid managers on upcoming deadlines and expiring securities."""
	from frappe.utils import date_diff, getdate

	today = getdate(nowdate())
	deadline_cutoff = add_days(today, 3)
	expiry_cutoff = add_days(today, 15)
	created = {"deadline_alerts": 0, "security_alerts": 0}

	open_tenders = frappe.get_all(
		"Tender",
		filters={"status": ["not in", ["Won / Awarded", "Lost", "Cancelled"]]},
		fields=["name", "tender_title", "submission_deadline", "bid_manager", "owner"],
	)
	for t in open_tenders:
		if not t.submission_deadline:
			continue
		due_date = getdate(t.submission_deadline)
		if today <= due_date <= getdate(deadline_cutoff):
			days_left = date_diff(due_date, today)
			recipient = t.bid_manager or t.owner or "Administrator"
			subject = _("Tender Deadline in {0} day(s): {1}").format(days_left, t.tender_title)
			msg = _("Submission deadline for Tender {0} ({1}) is {2}.").format(
				t.name, t.tender_title, t.submission_deadline
			)
			if _create_daily_tender_notification(recipient, t.name, subject, msg):
				created["deadline_alerts"] += 1

	expiring_securities = frappe.db.sql(
		"""
		SELECT
			tsd.parent AS tender_name,
			tsd.security_type,
			tsd.instrument_no,
			tsd.amount,
			tsd.expiry_date,
			t.tender_title,
			t.bid_manager,
			t.owner
		FROM `tabTender Security Deposit` tsd
		INNER JOIN `tabTender` t ON t.name = tsd.parent
		WHERE tsd.release_status = 'Active'
		  AND tsd.expiry_date IS NOT NULL
		  AND tsd.expiry_date <= %(expiry_cutoff)s
		""",
		{"expiry_cutoff": expiry_cutoff},
		as_dict=True,
	)
	for sec in expiring_securities:
		days_left = date_diff(getdate(sec.expiry_date), today)
		recipient = sec.bid_manager or sec.owner or "Administrator"
		status_txt = _("expired {0} day(s) ago").format(abs(days_left)) if days_left < 0 else _("expiring in {0} day(s)").format(days_left)
		subject = _("Tender Security {0}: {1}").format(status_txt, sec.tender_name)
		msg = _("{0} ({1}) of amount {2} for Tender {3} ({4}) has expiry date {5}.").format(
			sec.security_type,
			sec.instrument_no or "N/A",
			sec.amount,
			sec.tender_name,
			sec.tender_title,
			sec.expiry_date,
		)
		if _create_daily_tender_notification(recipient, sec.tender_name, subject, msg):
			created["security_alerts"] += 1

	return created
