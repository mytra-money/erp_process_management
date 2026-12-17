import frappe
from frappe.tests.utils import FrappeTestCase


class TestUATSignOff(FrappeTestCase):
	def test_pass_percentage_calculation(self):
		doc = frappe.get_doc(
			{
				"doctype": "UAT Sign Off",
				"uat_details": [
					{"status": "Passed"},
					{"status": "Passed"},
					{"status": "Failed"},
					{"status": "Passed"},
				],
			}
		)
		doc.validate()
		self.assertEqual(doc.pass_percentage, 75.0)
