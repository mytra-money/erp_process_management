import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import date_diff, getdate

READINESS_FIELDS = [
	"overall_understanding",
	"core_modules",
	"hrms_payroll",
	"manufacturing",
	"other_products",
	"doctypes_print_formats",
	"system_settings_module_settings_global_defaults",
	"user_and_role_permissions",
	"implementation_process",
	"project_management_basics",
	"communication_skills",
	"solutioning",
	"escalation_protocols",
	"uat_management",
	"change_management",
	"hypercare_playbook",
]


class ConsultantReadiness(Document):
	def validate(self):
		checked = sum(1 for f in READINESS_FIELDS if self.get(f))
		self.readiness_score = round((checked / len(READINESS_FIELDS)) * 100.0, 2)

		if self.date_of_joining and self.completion_date:
			if getdate(self.completion_date) < getdate(self.date_of_joining):
				frappe.throw(_("Completion Date cannot be before Date of Joining."))
			self.joining_to_ready_tat_days = date_diff(self.completion_date, self.date_of_joining)
