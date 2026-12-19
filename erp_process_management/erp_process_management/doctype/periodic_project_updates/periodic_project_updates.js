frappe.ui.form.on("Periodic Project Updates", {
	refresh(frm) {
		if (frm.doc.project) {
			frm.add_custom_button(__("Fetch Task Metrics"), () => {
				frappe.call({
					method: "erp_process_management.erp_process_management.doctype.periodic_project_updates.periodic_project_updates.get_project_task_metrics",
					args: { project: frm.doc.project },
					callback(r) {
						if (r.message) {
							frm.set_value("total_tasks_count", r.message.total_tasks_count);
							frm.set_value("overdue_tasks_count", r.message.overdue_tasks_count);
							frm.set_value("overdue_tasks_percentage", r.message.overdue_tasks_percentage);
							frm.set_value("overall_health", r.message.suggested_health);
							if (!frm.doc.percent_completed && r.message.percent_completed !== undefined) {
								frm.set_value("percent_completed", r.message.percent_completed);
							}
						}
					},
				});
			}, __("Fetch"));

			frm.add_custom_button(__("Fetch Activities from Tasks"), () => {
				const run_fetch = () => {
					frappe.call({
						method: "erp_process_management.erp_process_management.doctype.periodic_project_updates.periodic_project_updates.get_project_task_tables",
						args: {
							project: frm.doc.project,
							update_on: frm.doc.update_on || null,
							reporting_till: frm.doc.reporting_till || null,
						},
						callback(r) {
							if (!r.message) return;
							frm.set_value("completed_activities", r.message.completed_activities);
							frm.set_value("ongoing_activities", r.message.ongoing_activities);
							frm.set_value("next_steps", r.message.next_steps);
							frm.set_value("bottlenecks", r.message.bottlenecks);
							const c = r.message.counts || {};
							frappe.show_alert({
								message: __(
									"Updated tables — Completed: {0}, Ongoing: {1}, Next Steps: {2}, Bottlenecks: {3}",
									[c.completed || 0, c.ongoing || 0, c.next_steps || 0, c.bottlenecks || 0]
								),
								indicator: "green",
							});
						},
					});
				};

				const hasContent =
					frm.doc.completed_activities ||
					frm.doc.ongoing_activities ||
					frm.doc.next_steps ||
					frm.doc.bottlenecks;
				if (hasContent) {
					frappe.confirm(
						__("This will replace the existing text in Completed Activities, Ongoing Activities, Next Steps, and Bottlenecks. Continue?"),
						run_fetch
					);
				} else {
					run_fetch();
				}
			}, __("Fetch"));
		}
	},
	project(frm) {
		if (!frm.doc.project) return;
		frappe.call({
			method: "erp_process_management.erp_process_management.doctype.periodic_project_updates.periodic_project_updates.get_project_task_metrics",
			args: { project: frm.doc.project },
			callback(r) {
				if (r.message) {
					frm.set_value("total_tasks_count", r.message.total_tasks_count);
					frm.set_value("overdue_tasks_count", r.message.overdue_tasks_count);
					frm.set_value("overdue_tasks_percentage", r.message.overdue_tasks_percentage);
					frm.set_value("overall_health", r.message.suggested_health);
					if (!frm.doc.percent_completed && r.message.percent_completed !== undefined) {
						frm.set_value("percent_completed", r.message.percent_completed);
					}
				}
			},
		});
	},
});
