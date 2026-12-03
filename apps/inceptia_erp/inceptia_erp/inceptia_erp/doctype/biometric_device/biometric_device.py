"""Controller and remote command helpers for Biometric Device DocType."""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class BiometricDevice(Document):
	pass


@frappe.whitelist()
def queue_device_command(device_name: str, command_type: str) -> str:
	"""Queue an ADMS command for a Biometric Device to pick up on next poll."""
	device = frappe.get_doc("Biometric Device", device_name)
	if not device.is_active:
		frappe.throw(_("Device {0} is inactive.").format(device_name))

	now_str = now_datetime().strftime("%Y-%m-%d %H:%M:%S")
	command_map = {
		"sync_time": f"SET TIME:{now_str}",
		"info": "INFO",
		"check": "CHECK",
		"open_door": "AC_UNCONDITIONAL_OPEN",
		"reboot": "REBOOT",
	}
	cmd_str = command_map.get(command_type)
	if not cmd_str:
		frappe.throw(_("Unsupported command type: {0}").format(command_type))

	cmd_doc = frappe.get_doc(
		{
			"doctype": "Biometric Device Command",
			"device": device.name,
			"serial_number": device.serial_number,
			"command": cmd_str,
			"status": "Pending",
		}
	).insert(ignore_permissions=True)
	return cmd_doc.name
