import frappe
from frappe.tests.utils import FrappeTestCase


class TestHandoverToSupport(FrappeTestCase):
	def test_support_tat_and_date_validation(self):
		doc = frappe.get_doc(
			{
				"doctype": "Handover To Support",
				"date_of_handover": "2026-12-10",
				"support_accepted_date": "2026-12-13",
			}
		)
		doc.validate()
		self.assertEqual(doc.implementation_to_support_tat_days, 3)

		doc.support_accepted_date = "2026-12-08"
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
