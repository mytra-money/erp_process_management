import frappe
from frappe.tests.utils import FrappeTestCase


class TestConsultantReadiness(FrappeTestCase):
	def test_readiness_score_and_tat(self):
		doc = frappe.get_doc(
			{
				"doctype": "Consultant Readiness",
				"date_of_joining": "2026-11-01",
				"completion_date": "2026-11-16",
				"overall_understanding": 1,
				"core_modules": 1,
				"implementation_process": 1,
				"uat_management": 1,
			}
		)
		doc.validate()
		self.assertEqual(doc.readiness_score, 25.0)
		self.assertEqual(doc.joining_to_ready_tat_days, 15)

		doc.completion_date = "2026-10-15"
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
