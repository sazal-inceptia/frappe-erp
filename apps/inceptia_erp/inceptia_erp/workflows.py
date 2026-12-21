"""Approval Workflows and System Notifications for Inceptia ERP."""

import frappe


def _ensure_workflow_action(action_name):
	if not frappe.db.exists("Workflow Action Master", action_name):
		frappe.get_doc(
			{
				"doctype": "Workflow Action Master",
				"workflow_action_name": action_name,
			}
		).insert(ignore_permissions=True)


def _ensure_workflow_state(state_name, style=""):
	if not frappe.db.exists("Workflow State", state_name):
		frappe.get_doc(
			{
				"doctype": "Workflow State",
				"workflow_state_name": state_name,
				"style": style,
			}
		).insert(ignore_permissions=True)


def _ensure_workflow(name, document_type, submit_roles, approver_roles):
	if frappe.db.exists("Workflow", name) or frappe.db.exists(
		"Workflow", {"document_type": document_type, "is_active": 1}
	):
		return

	states = [
		{"state": "Draft", "doc_status": "0", "allow_edit": submit_roles[0]},
		{"state": "Pending Approval", "doc_status": "0", "allow_edit": approver_roles[0]},
		{"state": "Approved", "doc_status": "1", "allow_edit": approver_roles[0]},
		{"state": "Rejected", "doc_status": "0", "allow_edit": submit_roles[0]},
	]

	transitions = []
	for role in submit_roles:
		transitions.append(
			{
				"state": "Draft",
				"action": "Submit for Approval",
				"next_state": "Pending Approval",
				"allowed": role,
				"allow_self_approval": 1,
			}
		)
		transitions.append(
			{
				"state": "Rejected",
				"action": "Revise",
				"next_state": "Draft",
				"allowed": role,
				"allow_self_approval": 1,
			}
		)

	for role in approver_roles:
		transitions.append(
			{
				"state": "Pending Approval",
				"action": "Approve",
				"next_state": "Approved",
				"allowed": role,
				"allow_self_approval": 1,
			}
		)
		transitions.append(
			{
				"state": "Pending Approval",
				"action": "Reject",
				"next_state": "Rejected",
				"allowed": role,
				"allow_self_approval": 1,
			}
		)

	frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": name,
			"document_type": document_type,
			"is_active": 1,
			"send_email_alert": 0,
			"workflow_state_field": "workflow_state",
			"states": states,
			"transitions": transitions,
		}
	).insert(ignore_permissions=True)


def _ensure_notification(name, document_type, subject, message, condition, recipient_role=None):
	if frappe.db.exists("Notification", name):
		return

	recipients = []
	if recipient_role:
		recipients.append({"receiver_by_role": recipient_role})
	else:
		recipients.append({"receiver_by_document_field": "owner"})

	frappe.get_doc(
		{
			"doctype": "Notification",
			"name": name,
			"enabled": 1,
			"channel": "System Notification",
			"document_type": document_type,
			"event": "Save",
			"condition": condition,
			"subject": subject,
			"message": message,
			"recipients": recipients,
		}
	).insert(ignore_permissions=True)


def setup_inceptia_workflows():
	"""Create missing Approval Workflows and System Notifications."""
	for state_name, style in [
		("Draft", ""),
		("Pending Approval", "Warning"),
		("Approved", "Success"),
		("Rejected", "Danger"),
	]:
		_ensure_workflow_state(state_name, style)

	for action_name in ["Submit for Approval", "Approve", "Reject", "Revise"]:
		_ensure_workflow_action(action_name)

	_ensure_workflow(
		"Inceptia Operational Expense Approval",
		"Operational Expense Entry",
		submit_roles=["Accounts User", "System Manager"],
		approver_roles=["Accounts Manager", "System Manager"],
	)
	_ensure_workflow(
		"Inceptia Leave Approval",
		"Leave Application",
		submit_roles=["Employee", "HR User", "System Manager"],
		approver_roles=["Leave Approver", "HR Manager", "System Manager"],
	)
	_ensure_workflow(
		"Inceptia Loan Approval",
		"Loan",
		submit_roles=["Loan Officer", "Accounts User", "System Manager"],
		approver_roles=["Loan Manager", "Accounts Manager", "System Manager"],
	)
	_ensure_tender_workflow()

	notification_specs = [
		(
			"Inceptia Purchase Order Pending Approval",
			"Purchase Order",
			"Purchase Order {{ doc.name }} awaiting approval",
			"Purchase Order {{ doc.name }} ({{ doc.supplier_name or doc.supplier }}) has been submitted for approval.",
			'doc.workflow_state == "Pending Approval"',
			"Purchase Manager",
		),
		(
			"Inceptia Operational Expense Pending Approval",
			"Operational Expense Entry",
			"Operational Expense {{ doc.name }} awaiting approval",
			"Operational Expense Entry {{ doc.name }} ({{ doc.paid_to }}) is pending approval.",
			'doc.workflow_state == "Pending Approval"',
			"Accounts Manager",
		),
		(
			"Inceptia Expense Claim Pending Approval",
			"Expense Claim",
			"Expense Claim {{ doc.name }} awaiting approval",
			"Expense Claim {{ doc.name }} for {{ doc.employee_name or doc.employee }} is pending approval.",
			'doc.workflow_state == "Pending Approval"',
			"Expense Approver",
		),
		(
			"Inceptia Leave Application Pending Approval",
			"Leave Application",
			"Leave Application {{ doc.name }} awaiting approval",
			"Leave Application {{ doc.name }} for {{ doc.employee_name or doc.employee }} is pending approval.",
			'doc.workflow_state == "Pending Approval"',
			"Leave Approver",
		),
		(
			"Inceptia Loan Pending Approval",
			"Loan",
			"Loan {{ doc.name }} awaiting approval",
			"Loan {{ doc.name }} for {{ doc.applicant }} is pending approval.",
			'doc.workflow_state == "Pending Approval"',
			"Loan Manager",
		),
		(
			"Inceptia Tender Technical Review",
			"Tender",
			"Tender {{ doc.name }} awaiting Technical Review",
			"Tender {{ doc.name }} ({{ doc.tender_title }}) has been submitted for technical & financial review.",
			'doc.workflow_state == "Technical Review"',
			"Sales Manager",
		),
	]

	for spec in notification_specs:
		_ensure_notification(*spec)

	frappe.db.commit()


def _ensure_tender_workflow():
	"""Create non-submittable stage approval workflow for Tender."""
	name = "Inceptia Tender Approval"
	if frappe.db.exists("Workflow", name) or frappe.db.exists(
		"Workflow", {"document_type": "Tender", "is_active": 1}
	):
		return

	for state_name, style in [
		("Draft", ""),
		("Technical Review", "Warning"),
		("Approved to Bid", "Info"),
		("Submitted", "Primary"),
		("Won / Awarded", "Success"),
		("Lost", "Danger"),
	]:
		_ensure_workflow_state(state_name, style)

	for action_name in [
		"Submit for Review",
		"Approve for Submission",
		"Return to Draft",
		"Mark Submitted",
		"Mark Won",
		"Mark Lost",
	]:
		_ensure_workflow_action(action_name)

	submit_roles = ["Sales User", "Purchase User", "Projects User", "System Manager"]
	approver_roles = ["Sales Manager", "Purchase Manager", "Projects Manager", "System Manager"]

	states = [
		{"state": "Draft", "doc_status": "0", "allow_edit": "Sales User"},
		{"state": "Technical Review", "doc_status": "0", "allow_edit": "Sales Manager"},
		{"state": "Approved to Bid", "doc_status": "0", "allow_edit": "Sales Manager"},
		{"state": "Submitted", "doc_status": "0", "allow_edit": "Sales Manager"},
		{"state": "Won / Awarded", "doc_status": "0", "allow_edit": "Sales Manager"},
		{"state": "Lost", "doc_status": "0", "allow_edit": "Sales Manager"},
	]

	transitions = []
	for role in submit_roles:
		transitions.append(
			{
				"state": "Draft",
				"action": "Submit for Review",
				"next_state": "Technical Review",
				"allowed": role,
				"allow_self_approval": 1,
			}
		)
	for role in approver_roles:
		transitions.extend(
			[
				{
					"state": "Technical Review",
					"action": "Approve for Submission",
					"next_state": "Approved to Bid",
					"allowed": role,
					"allow_self_approval": 1,
				},
				{
					"state": "Technical Review",
					"action": "Return to Draft",
					"next_state": "Draft",
					"allowed": role,
					"allow_self_approval": 1,
				},
				{
					"state": "Approved to Bid",
					"action": "Mark Submitted",
					"next_state": "Submitted",
					"allowed": role,
					"allow_self_approval": 1,
				},
				{
					"state": "Submitted",
					"action": "Mark Won",
					"next_state": "Won / Awarded",
					"allowed": role,
					"allow_self_approval": 1,
				},
				{
					"state": "Submitted",
					"action": "Mark Lost",
					"next_state": "Lost",
					"allowed": role,
					"allow_self_approval": 1,
				},
			]
		)

	frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": name,
			"document_type": "Tender",
			"is_active": 1,
			"send_email_alert": 0,
			"workflow_state_field": "workflow_state",
			"states": states,
			"transitions": transitions,
		}
	).insert(ignore_permissions=True)
