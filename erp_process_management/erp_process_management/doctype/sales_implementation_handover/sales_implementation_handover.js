frappe.ui.form.on("Sales Implementation Handover", {
	refresh(frm) {
		if (!frm.is_new() && !frm.doc.project && frm.doc.docstatus === 1) {
			frm.add_custom_button(__("Create Project"), () => {
				frappe.call({
					method: "erp_process_management.erp_process_management.doctype.sales_implementation_handover.sales_implementation_handover.create_project_from_handover",
					args: { handover_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.msgprint(__("Project {0} created and linked.", [r.message]));
							frm.reload_doc();
						}
					},
				});
			}, __("Actions"));
		}
		if (frm.doc.project) {
			frm.add_custom_button(__("Open Project"), () => {
				frappe.set_route("Form", "Project", frm.doc.project);
			}, __("Actions"));
		}
	},
	deal_won_date(frm) {
		frm.trigger("compute_tat");
	},
	handover_date(frm) {
		frm.trigger("compute_tat");
	},
	compute_tat(frm) {
		if (frm.doc.deal_won_date && frm.doc.handover_date) {
			frm.set_value("handover_tat_days", frappe.datetime.get_diff(frm.doc.handover_date, frm.doc.deal_won_date));
		}
	},
});
