import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class PeriodicProjectUpdates(Document):
	def validate(self):
		if self.update_on and self.reporting_till:
			if getdate(self.reporting_till) < getdate(self.update_on):
				frappe.throw(_("Reporting Till cannot be before Reporting From."))

		if self.project:
			metrics = get_project_task_metrics(self.project)
			self.total_tasks_count = metrics["total_tasks_count"]
			self.overdue_tasks_count = metrics["overdue_tasks_count"]
			self.overdue_tasks_percentage = metrics["overdue_tasks_percentage"]
			if self.percent_completed in (None, ""):
				self.percent_completed = metrics["percent_completed"]
			if self.is_new() or not self.overall_health:
				self.overall_health = metrics["suggested_health"]


@frappe.whitelist()
def get_project_task_metrics(project: str) -> dict:
	total = frappe.db.count("Task", {"project": project, "status": ["!=", "Cancelled"]})
	overdue = frappe.db.count(
		"Task",
		{
			"project": project,
			"status": ["not in", ["Completed", "Cancelled"]],
			"exp_end_date": ["<", today()],
		},
	)
	pct = round((overdue / total) * 100.0, 2) if total else 0.0
	percent_complete = frappe.db.get_value("Project", project, "percent_complete") or 0.0
	if pct <= 10.0:
		health = "On Track"
	elif pct <= 25.0:
		health = "At Risk"
	else:
		health = "Critical"
	return {
		"total_tasks_count": total,
		"overdue_tasks_count": overdue,
		"overdue_tasks_percentage": pct,
		"percent_completed": percent_complete,
		"suggested_health": health,
	}
