"""Controller and 1-click ERP conversions for Tender DocType."""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, flt, nowdate


class Tender(Document):
	def validate(self):
		self._calculate_boq_totals()
		self._rank_vendor_bids()
		self._validate_submission_checklist()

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
