import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, date_diff, escape_html, formatdate, getdate, today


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


def _render_task_table(rows: list[dict], date_label: str, date_key: str) -> str:
	if not rows:
		return "<p><em>No tasks for this period.</em></p><p><br></p>"

	# Use <tbody><tr><td> (no <thead>/<th>) because Frappe's Quill editor collapses <th> cells into column 1
	header_row = (
		'<tr style="background-color:#f3f4f6;">'
		'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;"><strong>#</strong></td>'
		'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:left;"><strong>Task</strong></td>'
		'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;"><strong>Status</strong></td>'
		f'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;"><strong>{escape_html(date_label)}</strong></td>'
		'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;"><strong>Progress</strong></td>'
		"</tr>"
	)

	body = [header_row]
	for idx, row in enumerate(rows, start=1):
		subject = escape_html(row.get("subject") or row.get("name") or "")
		status = escape_html(row.get("status") or "")
		raw_date = row.get(date_key) or row.get("exp_end_date") or row.get("exp_start_date")
		date_str = formatdate(raw_date) if raw_date else "—"
		progress = f"{round(float(row.get('progress') or 0))}%"
		body.append(
			"<tr>"
			f'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;">{idx}</td>'
			f'<td style="border:1px solid #d1d5db;padding:6px 8px;">{subject}</td>'
			f'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;">{status}</td>'
			f'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;">{date_str}</td>'
			f'<td style="border:1px solid #d1d5db;padding:6px 8px;text-align:center;">{progress}</td>'
			"</tr>"
		)

	return (
		'<table class="table table-bordered" style="width:100%;border-collapse:collapse;font-size:12px;">'
		f"<tbody>{''.join(body)}</tbody>"
		"</table>"
		"<p><br></p>"
	)


@frappe.whitelist()
def get_project_task_tables(
	project: str, update_on: str | None = None, reporting_till: str | None = None
) -> dict:
	tasks = frappe.get_all(
		"Task",
		filters={
			"project": project,
			"is_group": 0,
			"status": ["not in", ["Cancelled", "Template"]],
		},
		fields=[
			"name",
			"subject",
			"status",
			"exp_start_date",
			"exp_end_date",
			"completed_on",
			"progress",
		],
		order_by="exp_start_date asc, exp_end_date asc, creation asc",
	)

	from_date = getdate(update_on) if update_on else None
	till_date = getdate(reporting_till) if reporting_till else None
	today_date = getdate(today())

	next_end_date = None
	if till_date:
		window_days = max(31, (date_diff(till_date, from_date) + 1)) if from_date else 31
		next_end_date = getdate(add_days(till_date, window_days))

	completed, ongoing, next_steps, bottlenecks = [], [], [], []

	for t in tasks:
		start_d = getdate(t.exp_start_date) if t.exp_start_date else None
		end_d = getdate(t.exp_end_date) if t.exp_end_date else None
		done_d = getdate(t.completed_on) if t.completed_on else end_d

		if t.status == "Completed":
			if from_date and till_date and done_d:
				if from_date <= done_d <= till_date:
					completed.append(t)
			else:
				completed.append(t)
			continue

		if end_d and end_d < today_date:
			bottlenecks.append(t)
			continue

		if till_date and start_d and start_d > till_date:
			if not next_end_date or start_d <= next_end_date:
				next_steps.append(t)
			continue

		ongoing.append(t)

	return {
		"completed_activities": _render_task_table(completed, "Completed On", "completed_on"),
		"ongoing_activities": _render_task_table(ongoing, "Due Date", "exp_end_date"),
		"next_steps": _render_task_table(next_steps, "Start Date", "exp_start_date"),
		"bottlenecks": _render_task_table(bottlenecks, "Due Date", "exp_end_date"),
		"counts": {
			"completed": len(completed),
			"ongoing": len(ongoing),
			"next_steps": len(next_steps),
			"bottlenecks": len(bottlenecks),
		},
	}
