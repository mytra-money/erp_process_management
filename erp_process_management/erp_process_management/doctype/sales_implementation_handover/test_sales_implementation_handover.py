import frappe
from frappe.tests.utils import FrappeTestCase


class TestSalesImplementationHandover(FrappeTestCase):
	def test_handover_tat_and_date_validations(self):
		doc = frappe.get_doc(
			{
				"doctype": "Sales Implementation Handover",
				"deal_won_date": "2026-12-01",
				"handover_date": "2026-12-05",
				"contract_start_date": "2026-12-10",
				"contract_end_date": "2027-03-31",
			}
		)
		doc.validate()
		self.assertEqual(doc.handover_tat_days, 4)

		doc.handover_date = "2026-11-28"
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

		doc.handover_date = "2026-12-05"
		doc.contract_end_date = "2026-12-01"
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
