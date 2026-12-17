import frappe
from frappe.tests.utils import FrappeTestCase


class TestSupportAgentReadiness(FrappeTestCase):
	def test_readiness_score_and_tat(self):
		doc = frappe.get_doc(
			{
				"doctype": "Support Agent Readiness",
				"date_of_joining": "2026-11-01",
				"completion_date": "2026-11-11",
				"overall_understanding": 1,
				"core_modules": 1,
				"troubleshooting_method": 1,
			}
		)
		doc.validate()
		self.assertEqual(doc.readiness_score, 20.0)
		self.assertEqual(doc.joining_to_ready_tat_days, 10)

		doc.completion_date = "2026-10-20"
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
