"""Controller for Biometric Punch Log DocType."""

import frappe
from frappe.model.document import Document


class BiometricPunchLog(Document):
	def on_update(self):
		"""If an Employee is manually linked to an Unmatched PIN punch, create Employee Checkin."""
		if (
			not self.flags.in_insert
			and self.employee
			and not self.employee_checkin
			and self.sync_status != "Synced"
		):
			from inceptia_erp.adms import sync_punch_log_to_checkin

			sync_punch_log_to_checkin(self)
