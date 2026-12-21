"""Standalone ZKTeco ADMS (iClock Push Protocol) receiver for direct machine sync.

Features:
- Auto-registers new biometric machines on first handshake/heartbeat (no manual SN setup).
- Auto-matches employees by Attendance Device ID, Employee ID, Employee Number, or
  machine USER name (from OPERLOG), and logs every raw punch in Biometric Punch Log.
- Dispatches remote commands (Sync Time, Refresh Info, Check, Open Door, Reboot).
"""

import re
from datetime import datetime

import frappe
from frappe.utils import now_datetime
from werkzeug.wrappers import Response

ADMS_PATHS = {
	"iclock/cdata",
	"iclock/cdata.aspx",
	"iclock/registry",
	"iclock/registry.aspx",
	"iclock/push",
	"iclock/push.aspx",
	"iclock/getrequest",
	"iclock/getrequest.aspx",
	"iclock/devicecmd",
	"iclock/devicecmd.aspx",
	"iclock/ping",
	"iclock/ping.aspx",
}

NON_ATTLOG_PREFIXES = {
	"USER",
	"FP",
	"FACE",
	"OPLOG",
	"BIODATA",
	"BIOPHOTO",
	"OPTIONS",
	"ERROR",
	"CMD",
}

STATUS_MODES = {
	"0": "Check-In",
	"1": "Check-Out",
	"2": "Break-Out",
	"3": "Break-In",
	"4": "Overtime-In",
	"5": "Overtime-Out",
}

VERIFY_MODES = {
	"0": "Password",
	"1": "Fingerprint",
	"2": "Card (RFID)",
	"3": "Password+FP",
	"4": "Card (RFID)",
	"15": "Face (Visible Light)",
	"20": "Face+FP",
	"25": "Palm",
	"200": "Other",
}

IN_STATUSES = {"0", "3", "4"}
OUT_STATUSES = {"1", "2", "5"}


def _get_param(*keys: str, default: str = "") -> str:
	lower_map = {k.lower(): v for k, v in (frappe.form_dict or {}).items()}
	for key in keys:
		val = lower_map.get(key.lower())
		if val is not None and str(val).strip():
			return str(val).strip()
	return default


def _extract_client_ip() -> str | None:
	xff = frappe.get_request_header("X-Forwarded-For") or frappe.get_request_header("X-Real-IP")
	if xff:
		return xff.split(",")[0].strip()
	info = _get_param("INFO")
	if info and "," in info:
		for part in info.split(","):
			part_str = part.strip()
			if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", part_str) and not part_str.startswith("127."):
				return part_str
	return getattr(frappe.local, "request_ip", None)


def _is_valid_punch_time(val: str) -> bool:
	for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M"):
		try:
			datetime.strptime(val, fmt)
			return True
		except ValueError:
			continue
	return False


def _resolve_log_type(default_log_type: str, status: str) -> str | None:
	if default_log_type in ("IN", "OUT"):
		return default_log_type
	status_str = str(status).strip()
	if status_str in IN_STATUSES:
		return "IN"
	if status_str in OUT_STATUSES:
		return "OUT"
	return None


def _parse_attlog_line(line: str) -> tuple[str, str, str, str] | None:
	"""Parse tab- or space-delimited ATTLOG line into (pin, punch_time, status, verify_type)."""
	stripped = (line or "").strip()
	if not stripped:
		return None

	parts = stripped.split("\t")
	if len(parts) < 2:
		ws_parts = stripped.split()
		if len(ws_parts) >= 3 and re.match(r"^\d{4}-\d{2}-\d{2}$", ws_parts[1]):
			parts = [ws_parts[0], f"{ws_parts[1]} {ws_parts[2]}"] + ws_parts[3:]
		else:
			parts = ws_parts

	if len(parts) < 2:
		return None

	pin = parts[0].strip()
	punch_time = parts[1].strip()
	status = parts[2].strip() if len(parts) > 2 else "0"
	verify_type = parts[3].strip() if len(parts) > 3 else "15"

	if not pin or "=" in pin or pin.startswith("~") or pin.upper() in NON_ATTLOG_PREFIXES:
		return None
	if not _is_valid_punch_time(punch_time):
		return None

	return pin, punch_time, status, verify_type


def _upsert_device(sn: str, is_ping: bool = False) -> tuple[str, bool]:
	"""Auto-register unknown Biometric Device by SN, or update IP/hardware metadata."""
	client_ip = _extract_client_ip()
	model = _get_param("Model")
	firmware = _get_param("FirmwareVersion", "version")
	push_ver = _get_param("PushOptionsFlag", "pushver")

	existing = frappe.db.get_value(
		"Biometric Device", {"serial_number": sn}, ["name", "is_active"], as_dict=True
	)
	now = now_datetime()

	if existing:
		updates = {"last_ping_at" if is_ping else "last_sync_at": now}
		if client_ip:
			updates["ip_address"] = client_ip
		if model:
			updates["model"] = model
		if firmware:
			updates["firmware_version"] = firmware
		if push_ver:
			updates["push_version"] = push_ver
		frappe.db.set_value("Biometric Device", existing.name, updates)
		frappe.db.commit()
		return existing.name, bool(existing.is_active)

	prev_user = frappe.session.user
	frappe.set_user("Administrator")
	try:
		doc = frappe.get_doc(
			{
				"doctype": "Biometric Device",
				"device_name": sn,
				"serial_number": sn,
				"is_active": 1,
				"auto_registered": 1,
				"ip_address": client_ip,
				"model": model or "ZKTeco ADMS",
				"firmware_version": firmware,
				"push_version": push_ver,
				"default_log_type": "Auto",
				"last_sync_at": now,
				"last_ping_at": now,
			}
		).insert(ignore_permissions=True)
		frappe.db.commit()
		return doc.name, True
	finally:
		frappe.set_user(prev_user)


def _resolve_employee(pin: str) -> str | None:
	"""Match Employee by attendance_device_id, Employee ID, or employee_number."""
	emp = frappe.db.get_value("Employee", {"attendance_device_id": pin, "status": "Active"}, "name")
	if emp:
		return emp
	emp = frappe.db.get_value("Employee", {"name": pin, "status": "Active"}, "name")
	if emp:
		return emp
	return frappe.db.get_value("Employee", {"employee_number": pin, "status": "Active"}, "name")


def sync_punch_log_to_checkin(punch_doc) -> str | None:
	"""Create an Employee Checkin from a Biometric Punch Log document."""
	from hrms.hr.doctype.employee_checkin.employee_checkin import add_log_based_on_employee_field

	if not punch_doc.employee:
		return None

	default_log_type = (
		frappe.db.get_value("Biometric Device", punch_doc.device, "default_log_type")
		if punch_doc.device
		else "Auto"
	) or "Auto"
	log_type = _resolve_log_type(default_log_type, punch_doc.status_code or "0")

	if not frappe.db.get_value("Employee", punch_doc.employee, "attendance_device_id"):
		frappe.db.set_value("Employee", punch_doc.employee, "attendance_device_id", punch_doc.pin)

	try:
		checkin = add_log_based_on_employee_field(
			employee_field_value=punch_doc.pin,
			timestamp=str(punch_doc.punch_time),
			device_id=punch_doc.serial_number,
			log_type=log_type,
		)
		checkin_name = checkin.name if checkin else None
		frappe.db.set_value(
			"Biometric Punch Log",
			punch_doc.name,
			{"employee_checkin": checkin_name, "sync_status": "Synced"},
		)
		shift = frappe.db.get_value("Employee", punch_doc.employee, "default_shift")
		if shift and frappe.db.get_value("Shift Type", shift, "enable_auto_attendance"):
			frappe.db.set_value("Shift Type", shift, "last_sync_of_checkin", now_datetime())
		return checkin_name
	except Exception:
		frappe.log_error(
			title=f"ADMS Checkin Sync Failed ({punch_doc.serial_number} / PIN {punch_doc.pin})",
			message=frappe.get_traceback(),
		)
		frappe.db.set_value("Biometric Punch Log", punch_doc.name, "sync_status", "Failed")
		return None


def _handle_operlog(lines: list[str], sn: str) -> int:
	"""Sync machine USER PIN=.. Name=.. lines to Employees and backfill unmatched punches."""
	synced = 0
	prev_user = frappe.session.user
	frappe.set_user("Administrator")
	try:
		for line in lines:
			if not line.upper().startswith("USER "):
				continue
			pin_match = re.search(r"\bPIN=([^\s\t]+)", line)
			name_match = re.search(r"\bName=([^\t\n]+?)(?:\s+(?:Pri|Passwd|Card|Grp|TZ|Verify)=|$)", line)
			if not pin_match:
				continue
			pin = pin_match.group(1).strip()
			device_user_name = name_match.group(1).strip() if name_match else ""
			if not pin:
				continue

			emp = _resolve_employee(pin)
			if not emp and device_user_name:
				emp = frappe.db.get_value(
					"Employee",
					{"employee_name": ["like", device_user_name], "status": "Active"},
					"name",
				)
			if emp and not frappe.db.get_value("Employee", emp, "attendance_device_id"):
				frappe.db.set_value("Employee", emp, "attendance_device_id", pin)
				synced += 1

			if emp:
				unmatched = frappe.get_all(
					"Biometric Punch Log",
					filters={"pin": pin, "sync_status": "Unmatched PIN"},
					pluck="name",
				)
				for log_name in unmatched:
					log_doc = frappe.get_doc("Biometric Punch Log", log_name)
					log_doc.employee = emp
					if device_user_name and not log_doc.device_user_name:
						log_doc.device_user_name = device_user_name
					log_doc.save(ignore_permissions=True)

		frappe.db.commit()
	finally:
		frappe.set_user(prev_user)
	return synced


class ADMSPageRenderer:
	"""Handle direct ZKTeco ADMS push protocol endpoints in Frappe."""

	def __init__(self, path, http_status_code=None):
		self.path = path
		self.http_status_code = http_status_code

	def can_render(self):
		clean_path = (self.path or "").strip("/")
		return clean_path in ADMS_PATHS

	def render(self):
		clean_path = (self.path or "").strip("/")
		sn = _get_param("SN")
		if not sn:
			return Response("ERROR: Missing SN", status=400, mimetype="text/plain")

		is_ping = clean_path in (
			"iclock/getrequest",
			"iclock/getrequest.aspx",
			"iclock/ping",
			"iclock/ping.aspx",
		)
		device_name, is_active = _upsert_device(sn, is_ping=is_ping)
		if not is_active:
			return Response("ERROR: Inactive device", status=403, mimetype="text/plain")

		if clean_path in ("iclock/cdata", "iclock/cdata.aspx", "iclock/registry", "iclock/registry.aspx") and frappe.request.method == "GET":
			now_ts = int(datetime.utcnow().timestamp())
			body = (
				f"GET OPTION FROM: {sn}\n"
				f"Stamp={now_ts}\n"
				f"OpStamp={now_ts}\n"
				f"PhotoStamp={now_ts}\n"
				"TransInterval=1\n"
				"TransTimes=00:00;14:00\n"
				"TransFlag=1111100000\n"
				"Realtime=1\n"
				"Delay=5\n"
				"RequestDelay=5\n"
				"ErrorDelay=3\n"
				"Encrypt=0\n"
				"PushOptionsFlag=1\n"
				"SupportPing=1\n"
				"PushOptions=User,AttLog,AttPhoto,BioData,BioPhoto\n"
			)
			return Response(body, status=200, mimetype="text/plain")

		if clean_path in ("iclock/cdata", "iclock/cdata.aspx", "iclock/push", "iclock/push.aspx") and frappe.request.method == "POST":
			table = _get_param("table", default="ATTLOG").upper()
			raw_body = frappe.request.get_data(as_text=True) or ""
			lines = [line.strip() for line in raw_body.splitlines() if line.strip()]

			if table in ("ATTLOG", "ATTLOG_RECORD"):
				return self._handle_attlog(device_name, sn, lines)
			if table in ("OPERLOG", "OPERLOG_RECORD"):
				_handle_operlog(lines, sn)
				return Response(f"OK: {len(lines)}", status=200, mimetype="text/plain")
			return Response("OK", status=200, mimetype="text/plain")

		if clean_path in ("iclock/getrequest", "iclock/getrequest.aspx"):
			cmd = frappe.get_all(
				"Biometric Device Command",
				filters={"serial_number": sn, "status": "Pending"},
				fields=["name", "command"],
				order_by="creation asc",
				limit=1,
			)
			if cmd:
				frappe.db.set_value(
					"Biometric Device Command",
					cmd[0].name,
					{"status": "Sent", "sent_at": now_datetime()},
				)
				frappe.db.commit()
				return Response(f"C:{cmd[0].name}:{cmd[0].command}", status=200, mimetype="text/plain")
			return Response("OK", status=200, mimetype="text/plain")

		if clean_path in ("iclock/devicecmd", "iclock/devicecmd.aspx"):
			cmd_id = _get_param("ID", "CmdID")
			ret_code = _get_param("Return", default="0")
			if cmd_id and frappe.db.exists("Biometric Device Command", cmd_id):
				frappe.db.set_value(
					"Biometric Device Command",
					cmd_id,
					{
						"status": "Success" if ret_code == "0" else "Failed",
						"completed_at": now_datetime(),
						"return_code": ret_code,
					},
				)
				frappe.db.commit()
			return Response("OK", status=200, mimetype="text/plain")

		return Response("OK", status=200, mimetype="text/plain")

	def _handle_attlog(self, device_name: str, sn: str, lines: list[str]) -> Response:
		processed = 0
		prev_user = frappe.session.user
		frappe.set_user("Administrator")
		try:
			for line in lines:
				parsed = _parse_attlog_line(line)
				if not parsed:
					continue
				pin, punch_time, status, verify_type = parsed

				if frappe.db.exists(
					"Biometric Punch Log",
					{"serial_number": sn, "pin": pin, "punch_time": punch_time},
				):
					processed += 1
					continue

				emp = _resolve_employee(pin)
				log_doc = frappe.get_doc(
					{
						"doctype": "Biometric Punch Log",
						"device": device_name,
						"serial_number": sn,
						"pin": pin,
						"punch_time": punch_time,
						"status_code": status,
						"status_name": STATUS_MODES.get(status, "Check-In"),
						"verify_type": verify_type,
						"verify_name": VERIFY_MODES.get(verify_type, "Other"),
						"employee": emp,
						"sync_status": "Unmatched PIN",
					}
				).insert(ignore_permissions=True)

				if emp:
					sync_punch_log_to_checkin(log_doc)

				processed += 1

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
