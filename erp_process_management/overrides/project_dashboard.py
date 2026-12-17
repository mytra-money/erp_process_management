from frappe import _


def get_data(data=None):
	data = data or {}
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
