frappe.ui.form.on("Go Live Sign Off", {
	refresh(frm) {
		if (!frm.doc.go_live_parameters || frm.doc.go_live_parameters.length === 0) {
			frm.add_custom_button(__("Populate Default Parameters"), () => {
				const defaults = [
					{ parameters: "Production Environment & Domain Configured" },
					{ parameters: "Automated Backups & Disaster Recovery Verified" },
					{ parameters: "User Roles & Permissions Audited" },
					{ parameters: "Opening Balances & Master Data Reconciled" },
					{ parameters: "UAT & Key User Training Signed Off" },
					{ parameters: "Hypercare & Support Escalation Matrix Shared" },
				];
				defaults.forEach((d) => frm.add_child("go_live_parameters", d));
				frm.refresh_field("go_live_parameters");
			});
		}
	},
	project_name(frm) {
		if (!frm.doc.project_name) return;
		if (!frm.doc.uat_sign_off) {
			frappe.db.get_list("UAT Sign Off", {
				filters: { project: frm.doc.project_name },
				fields: ["name"],
				order_by: "creation desc",
				limit: 1,
			}).then((r) => {
				if (r && r.length) frm.set_value("uat_sign_off", r[0].name);
			});
		}
		if (!frm.doc.training_sign_off) {
			frappe.db.get_list("Training Sign Off", {
				filters: { project_name: frm.doc.project_name },
				fields: ["name"],
				order_by: "creation desc",
				limit: 1,
			}).then((r) => {
				if (r && r.length) frm.set_value("training_sign_off", r[0].name);
			});
		}
	},
});
