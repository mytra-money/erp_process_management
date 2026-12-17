from frappe.model.document import Document


class ProjectFeedback(Document):
	def validate(self):
		self.rca_required = 1 if (self.overall_satisfaction or 0) <= 0.6 else 0
