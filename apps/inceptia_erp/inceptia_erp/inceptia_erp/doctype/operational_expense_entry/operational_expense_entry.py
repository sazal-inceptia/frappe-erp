import frappe
from frappe import _
from frappe.utils import flt
from erpnext.accounts.general_ledger import make_gl_entries, make_reverse_gl_entries
from erpnext.controllers.accounts_controller import AccountsController


class OperationalExpenseEntry(AccountsController):
	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(_("Expense Amount must be greater than zero."))
		if not self.expense_account:
			cat = self.expense_subcategory or self.expense_category
			if cat:
				self.expense_account = frappe.db.get_value(
					"Inceptia Expense Category", cat, "default_expense_account"
				)
		if not self.cost_center:
			self.cost_center = frappe.get_cached_value("Company", self.company, "cost_center")

	def on_submit(self):
		self.make_gl_entries()

	def on_cancel(self):
		self.ignore_linked_doctypes = ("GL Entry",)
		make_reverse_gl_entries(voucher_type=self.doctype, voucher_no=self.name)

	def make_gl_entries(self):
		currency = frappe.get_cached_value("Company", self.company, "default_currency")
		gl_entries = [
			self.get_gl_dict(
				{
					"account": self.expense_account,
					"debit": flt(self.amount),
					"debit_in_account_currency": flt(self.amount),
					"cost_center": self.cost_center,
					"project": self.project,
					"remarks": self.remarks or f"Operational Expense: {self.paid_to}",
				},
				currency,
			),
			self.get_gl_dict(
				{
					"account": self.payment_account,
					"credit": flt(self.amount),
					"credit_in_account_currency": flt(self.amount),
					"cost_center": self.cost_center,
					"remarks": self.remarks or f"Operational Expense Paid To: {self.paid_to}",
				},
				currency,
			),
		]
		make_gl_entries(gl_entries)
