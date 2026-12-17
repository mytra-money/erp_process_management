import frappe
from frappe.tests.utils import FrappeTestCase


class TestObjectiveMonitoring(FrappeTestCase):
	def test_lower_is_better_and_higher_is_better_calculation(self):
		doc = frappe.get_doc(
			{
				"doctype": "Objective Monitoring",
				"objectives": [
					{"target": 5, "actual": 2, "lower_is_better": 1},
					{"target": 100, "actual": 80, "lower_is_better": 0},
					{"target": 5, "actual": 10, "lower_is_better": 1},
				],
			}
		)
		doc.validate()

		self.assertEqual(doc.objectives[0].achievement_percentage, 100.0)
		self.assertEqual(doc.objectives[0].result, "Passed")

		self.assertEqual(doc.objectives[1].achievement_percentage, 80.0)
		self.assertEqual(doc.objectives[1].result, "Failed")

		self.assertEqual(doc.objectives[2].achievement_percentage, 50.0)
		self.assertEqual(doc.objectives[2].result, "Failed")

		self.assertEqual(doc.overall_score, 76.67)
