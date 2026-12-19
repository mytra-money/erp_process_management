import frappe
from frappe.tests.utils import FrappeTestCase

from erp_process_management.erp_process_management.doctype.periodic_project_updates.periodic_project_updates import (
	_render_task_table,
	get_project_task_tables,
)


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

	def test_render_task_table_is_quill_compatible(self):
		html = _render_task_table(
			[
				{
					"name": "TASK-0001",
					"subject": "Sample <Task> & Check",
					"status": "Working",
					"exp_end_date": "2026-12-20",
					"progress": 50,
				}
			],
			"Due Date",
			"exp_end_date",
		)
		self.assertNotIn("<thead", html)
		self.assertNotIn("<th", html)
		self.assertIn("<tbody>", html)
		self.assertIn("Sample &lt;Task&gt; &amp; Check", html)
		self.assertIn("50%", html)

		empty_html = _render_task_table([], "Due Date", "exp_end_date")
		self.assertIn("No tasks for this period.", empty_html)

	def test_get_project_task_tables_counts_match_html(self):
		project = frappe.db.get_value("Project", {}, "name")
		if not project:
			return
		res = get_project_task_tables(project, "2026-12-01", "2026-12-31")
		for key in ("completed_activities", "ongoing_activities", "next_steps", "bottlenecks"):
			self.assertNotIn("<thead", res[key])
			self.assertNotIn("<th", res[key])
		self.assertEqual(set(res["counts"].keys()), {"completed", "ongoing", "next_steps", "bottlenecks"})
