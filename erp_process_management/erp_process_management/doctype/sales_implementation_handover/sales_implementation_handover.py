import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import date_diff, getdate, strip_html


class SalesImplementationHandover(Document):
	def validate(self):
		if self.deal_won_date and self.handover_date:
			if getdate(self.handover_date) < getdate(self.deal_won_date):
				frappe.throw(_("Handover Date cannot be before Deal Won Date."))
			self.handover_tat_days = date_diff(self.handover_date, self.deal_won_date)
		if self.contract_start_date and self.contract_end_date:
			if getdate(self.contract_end_date) < getdate(self.contract_start_date):
				frappe.throw(_("Contract End Date cannot be before Contract Start Date."))


@frappe.whitelist()
def create_project_from_handover(handover_name: str) -> str:
	doc = frappe.get_doc("Sales Implementation Handover", handover_name)
	if doc.project:
		return doc.project

	champion_name = ""
	champion_email = ""
	for st in doc.stakeholders or []:
		if st.project_role == "Champion" or not champion_name:
			champion_name = st.stakeholder_name or ""
			champion_email = st.email or ""
			if st.project_role == "Champion":
				break

	summary = strip_html(doc.business_context_and_win_reasons or "")[:500]

	project = frappe.get_doc(
		{
			"doctype": "Project",
			"project_name": doc.project_title or f"{doc.customer} - Implementation",
			"customer": doc.customer,
			"expected_start_date": doc.handover_date,
			"expected_end_date": doc.promised_go_live_date,
			"sales_implementation_handover": doc.name,
			"project_manager": doc.implementation_owner,
			"customer_project_champion": champion_name,
			"customer_champion_email": champion_email,
			"project_status_summary": summary,
		}
	)
	project.insert(ignore_permissions=True)
	doc.db_set("project", project.name)
	return project.name
