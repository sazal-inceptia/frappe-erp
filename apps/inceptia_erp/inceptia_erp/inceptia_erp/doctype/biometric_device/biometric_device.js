frappe.ui.form.on("Biometric Device", {
	refresh(frm) {
		if (frm.is_new() || !frm.doc.is_active) return;

		const queueCmd = (command_type, label) => {
			frappe.call({
				method: "inceptia_erp.inceptia_erp.doctype.biometric_device.biometric_device.queue_device_command",
				args: { device_name: frm.doc.name, command_type },
				callback(r) {
					if (r.message) {
						frappe.show_alert({
							message: __("{0} queued ({1})", [label, r.message]),
							indicator: "green",
						});
					}
				},
			});
		};

		frm.add_custom_button(__("Sync Time"), () => queueCmd("sync_time", __("Time Sync")), __("Device Actions"));
		frm.add_custom_button(__("Refresh Info"), () => queueCmd("info", __("Info Refresh")), __("Device Actions"));
		frm.add_custom_button(__("Check Connection"), () => queueCmd("check", __("Connection Check")), __("Device Actions"));
		frm.add_custom_button(__("Open Door"), () => queueCmd("open_door", __("Open Door")), __("Device Actions"));
		frm.add_custom_button(__("Reboot"), () => {
			frappe.confirm(__("Are you sure you want to reboot device {0}?", [frm.doc.device_name]), () => {
				queueCmd("reboot", __("Reboot"));
			});
		}, __("Device Actions"));
	},
});
