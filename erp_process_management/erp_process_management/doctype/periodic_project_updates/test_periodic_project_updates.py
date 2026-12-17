import frappe
from frappe.tests.utils import FrappeTestCase


class TestPeriodicProjectUpdates(FrappeTestCase):
	def test_reporting_till_before_update_on_raises(self):
		doc = frappe.get_doc(
			{
				"doctype": "Periodic Project Updates",
				"update_on": "2026-12-10",
				"reporting_till": "2026-12-05",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
