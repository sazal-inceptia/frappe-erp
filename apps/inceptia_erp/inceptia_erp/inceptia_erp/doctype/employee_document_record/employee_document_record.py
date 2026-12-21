from frappe.model.document import Document
from frappe.utils import date_diff, getdate, today


class EmployeeDocumentRecord(Document):
	def validate(self):
		if self.expiry_date:
			days_left = date_diff(getdate(self.expiry_date), getdate(today()))
			if days_left < 0:
				self.status = "Expired"
			elif days_left <= 30:
				self.status = "Expiring Soon"
			else:
				self.status = "Valid"
		else:
			self.status = "Valid"
