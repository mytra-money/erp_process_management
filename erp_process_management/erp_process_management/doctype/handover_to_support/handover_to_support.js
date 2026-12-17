frappe.ui.form.on("Handover To Support", {
	refresh(frm) {
		if (frm.doc.project) {
			frm.add_custom_button(__("Auto-Populate from Project & Sign-Offs"), () => {
				frappe.call({
					method: "erp_process_management.erp_process_management.doctype.handover_to_support.handover_to_support.get_project_handover_defaults",
					args: { project: frm.doc.project },
					callback(r) {
						if (!r.message) return;
						if (r.message.go_live_date && !frm.doc.go_live_date) {
							frm.set_value("go_live_date", r.message.go_live_date);
						}
						if (r.message.stakeholders?.length && (!frm.doc.project_stakeholders || frm.doc.project_stakeholders.length === 0)) {
							r.message.stakeholders.forEach((row) => frm.add_child("project_stakeholders", row));
							frm.refresh_field("project_stakeholders");
						}
						if (r.message.sign_offs?.length && (!frm.doc.acceptance_and_sign_off_details || frm.doc.acceptance_and_sign_off_details.length === 0)) {
							r.message.sign_offs.forEach((row) => frm.add_child("acceptance_and_sign_off_details", row));
							frm.refresh_field("acceptance_and_sign_off_details");
						}
					},
				});
			});
		}
	},
	date_of_handover(frm) {
		frm.trigger("compute_tat");
	},
	support_accepted_date(frm) {
		frm.trigger("compute_tat");
	},
	compute_tat(frm) {
		if (frm.doc.date_of_handover && frm.doc.support_accepted_date) {
			frm.set_value(
				"implementation_to_support_tat_days",
				frappe.datetime.get_diff(frm.doc.support_accepted_date, frm.doc.date_of_handover)
			);
		}
	},
});

frappe.ui.form.on("Stakeholders", {
	contact(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (!row.contact) return;

		frappe.db.get_value("Contact", row.contact, ["full_name", "designation", "email_id", "phone", "mobile_no"], (r) => {
			if (!r) return;
			if (!row.individuals_involved && r.full_name) {
				frappe.model.set_value(cdt, cdn, "individuals_involved", r.full_name);
			}
			if (!row.role && r.designation) {
				frappe.model.set_value(cdt, cdn, "role", r.designation);
			}
			const contact_details = [r.email_id, r.phone || r.mobile_no].filter(Boolean).join(" / ");
			if (contact_details) {
				frappe.model.set_value(cdt, cdn, "contact_details", contact_details);
			}
		});
	},
});
