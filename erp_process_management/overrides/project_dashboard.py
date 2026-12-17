from frappe import _


def get_data(data=None):
	data = data or {}
	data.setdefault("non_standard_fieldnames", {})
	data["non_standard_fieldnames"].update(
		{
			"Go Live Sign Off": "project_name",
			"Training Sign Off": "project_name",
		}
	)
	data.setdefault("transactions", [])
	data["transactions"].append(
		{
			"label": _("ERP Process Management"),
			"items": [
				"Sales Implementation Handover",
				"Periodic Project Updates",
				"Minutes of Meeting",
				"Project Feedback",
				"Training Sign Off",
				"UAT Sign Off",
				"Go Live Sign Off",
				"Handover To Support",
			],
		}
	)
	return data
