import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import date_diff, getdate


class HandoverToSupport(Document):
	def validate(self):
		if self.date_of_handover and self.support_accepted_date:
			if getdate(self.support_accepted_date) < getdate(self.date_of_handover):
				frappe.throw(_("Support Accepted Date cannot be before Date of Handover."))
			self.implementation_to_support_tat_days = date_diff(
				self.support_accepted_date, self.date_of_handover
			)


@frappe.whitelist()
def get_project_handover_defaults(project: str) -> dict:
	stakeholders = []
	handover_name = frappe.db.get_value("Project", project, "sales_implementation_handover")
	if handover_name and frappe.db.exists("Sales Implementation Handover", handover_name):
		handover = frappe.get_doc("Sales Implementation Handover", handover_name)
		for st in handover.stakeholders or []:
			stakeholders.append(
				{
					"contact": st.contact,
					"party_type": "Customer",
					"party_name": handover.customer,
					"individuals_involved": st.stakeholder_name,
					"role": st.project_role or st.designation,
					"contact_details": " / ".join(filter(None, [st.email, st.phone])),
				}
			)

	sign_offs = []
	for dt, proj_field, date_field in (
		("Training Sign Off", "project", "client_signature_date"),
		("UAT Sign Off", "project", "client_signature_date"),
		("Go Live Sign Off", "project", "go_live_announced_on"),
	):
		rows = frappe.get_all(
			dt,
			filters={proj_field: project},
			fields=["name", date_field, "creation"],
			order_by="creation asc",
		)
		for r in rows:
			sign_offs.append(
				{
					"document_type": dt,
					"document_link": r.name,
					"date_of_sign_off": r.get(date_field) or str(r.creation)[:10],
				}
			)

	latest_go_live = frappe.db.get_value(
		"Go Live Sign Off",
		{"project": project},
		"go_live_announced_on",
		order_by="creation desc",
	)
	return {
		"stakeholders": stakeholders,
		"sign_offs": sign_offs,
		"go_live_date": latest_go_live,
	}
