"""ZKTeco ADMS (iClock Push Protocol) HTTP receiver for direct biometric sync."""

import frappe
from frappe.utils import now_datetime
from werkzeug.wrappers import Response

ADMS_PATHS = {"iclock/cdata", "iclock/getrequest", "iclock/devicecmd"}


class ADMSPageRenderer:
	"""Handle ZKTeco ADMS push protocol endpoints directly in Frappe."""

	def __init__(self, path, http_status_code=None):
		self.path = path
		self.http_status_code = http_status_code

	def can_render(self):
		clean_path = (self.path or "").strip("/")
		return clean_path in ADMS_PATHS

	def render(self):
		clean_path = (self.path or "").strip("/")
		sn = (frappe.form_dict.get("SN") or "").strip()
		if not sn:
			return Response("ERROR: Missing SN", status=400, mimetype="text/plain")

		device_name = frappe.db.get_value(
			"Biometric Device", {"serial_number": sn, "is_active": 1}, "name"
		)
		if not device_name:
			return Response("ERROR: Unregistered or inactive device", status=403, mimetype="text/plain")

		if clean_path == "iclock/cdata":
			if frappe.request.method == "GET":
				body = (
					f"GET OPTION FROM: {sn}\n"
					"ATTLOGStamp=None\n"
					"OPERLOGStamp=9999\n"
					"Delay=30\n"
					"TransTimes=00:00;14:05\n"
					"TransInterval=1\n"
					"TransFlag=1111000000\n"
					"Realtime=1\n"
					"Encrypt=0\n"
				)
				frappe.db.set_value("Biometric Device", device_name, "last_sync_at", now_datetime())
				frappe.db.commit()
				return Response(body, status=200, mimetype="text/plain")

			table = (frappe.form_dict.get("table") or "").upper()
			if table == "ATTLOG":
				return self._handle_attlog(device_name, sn)
			return Response("OK", status=200, mimetype="text/plain")

		if clean_path in ("iclock/getrequest", "iclock/devicecmd"):
			frappe.db.set_value("Biometric Device", device_name, "last_sync_at", now_datetime())
			frappe.db.commit()
			return Response("OK", status=200, mimetype="text/plain")

		return Response("OK", status=200, mimetype="text/plain")

	def _handle_attlog(self, device_name: str, sn: str) -> Response:
		from hrms.hr.doctype.employee_checkin.employee_checkin import (
			add_log_based_on_employee_field,
		)

		raw_body = frappe.request.get_data(as_text=True) or ""
		default_log_type = frappe.db.get_value("Biometric Device", device_name, "default_log_type") or "Auto"
		processed = 0

		prev_user = frappe.session.user
		frappe.set_user("Administrator")
		try:
			for line in raw_body.splitlines():
				line = line.strip()
				if not line:
					continue
				parts = line.split("\t")
				if len(parts) < 2:
					continue
				pin = parts[0].strip()
				timestamp = parts[1].strip()
				status = parts[2].strip() if len(parts) > 2 else ""

				if not pin or not timestamp:
					continue

				log_type = None
				if default_log_type in ("IN", "OUT"):
					log_type = default_log_type
				elif status in ("0", "4"):
					log_type = "IN"
				elif status in ("1", "5"):
					log_type = "OUT"

				try:
					add_log_based_on_employee_field(
						employee_field_value=pin,
						timestamp=timestamp,
						device_id=sn,
						log_type=log_type,
					)
					processed += 1
				except Exception:
					frappe.log_error(
						title=f"ADMS Checkin Failed ({sn} / PIN {pin})",
						message=frappe.get_traceback(),
					)

			current_total = frappe.db.get_value("Biometric Device", device_name, "total_logs_received") or 0
			frappe.db.set_value(
				"Biometric Device",
				device_name,
				{
					"last_sync_at": now_datetime(),
					"total_logs_received": current_total + processed,
				},
			)
			frappe.db.commit()
		finally:
			frappe.set_user(prev_user)

		return Response(f"OK: {processed}", status=200, mimetype="text/plain")
