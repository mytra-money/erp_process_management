from frappe.model.document import Document


class UATSignOff(Document):
	def validate(self):
		total = len(self.uat_details or [])
		passed = sum(1 for row in (self.uat_details or []) if row.status == "Passed")
		self.pass_percentage = round((passed / total) * 100.0, 2) if total else 0.0
