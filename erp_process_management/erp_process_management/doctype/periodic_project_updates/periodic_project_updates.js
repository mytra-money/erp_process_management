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
			});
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
