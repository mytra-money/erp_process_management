from frappe.model.document import Document


class ObjectiveMonitoring(Document):
	def validate(self):
		total_pct = 0.0
		count = 0
		for row in self.objectives or []:
			target = float(row.target or 0)
			actual = float(row.actual or 0)
			if target > 0:
				if row.lower_is_better:
					pct = (target / actual * 100.0) if actual > 0 else 100.0
					passed = actual <= target
				else:
					pct = (actual / target) * 100.0
					passed = actual >= target
			else:
				pct = 100.0 if actual == 0 else 0.0
				passed = actual == 0

			row.achievement_percentage = round(min(pct, 100.0), 2)
			if not row.result:
				row.result = "Passed" if passed else "Failed"
			total_pct += row.achievement_percentage
			count += 1

		self.overall_score = round(total_pct / count, 2) if count else 0.0
