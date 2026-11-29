// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

frappe.provide("erpnext.projects");

frappe.ui.form.on("Task", {
	setup: function (frm) {
		frm.add_fetch("type", "weight", "task_weight");
		frm.make_methods = {
			Timesheet: () =>
				frappe.model.open_mapped_doc({
					method: "erpnext.projects.doctype.task.task.make_timesheet",
					frm: frm,
				}),
		};
	},
	onload: function (frm) {
		frm.set_query("project", function () {
			return {
				query: "erpnext.controllers.queries.get_project_name",
			};
		});

		frm.set_query("task", "depends_on", function () {
			let filters = {
				name: ["!=", frm.doc.name],
			};
			if (frm.doc.project) filters["project"] = frm.doc.project;
			return {
				filters: filters,
			};
		});

		frm.set_query("parent_task", function () {
			let filters = {
				is_group: 1,
				name: ["!=", frm.doc.name],
			};
			if (frm.doc.project) filters["project"] = frm.doc.project;
			return {
				filters: filters,
			};
		});
	},

	is_group: function (frm) {
		if (frm.is_new()) return;

		frappe.call({
			method: "erpnext.projects.doctype.task.task.check_if_child_exists",
			args: {
				name: frm.doc.name,
			},
			callback: function (r) {
				if (r.message.length > 0) {
					let message = __(
						"Cannot convert Task to non-group because the following child Tasks exist: {0}.",
						[r.message.join(", ")]
					);
					frappe.msgprint(message);
					frm.reload_doc();
				}
			},
		});
	},

	validate: function (frm) {
		frm.doc.project && frappe.model.remove_from_locals("Project", frm.doc.project);
	},
});

frappe.ui.form.on("Task Checklist Item", {
	completed: function (frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.completed) {
			frappe.model.set_value(cdt, cdn, "completed_by", frappe.session.user);
			frappe.model.set_value(cdt, cdn, "completed_on", frappe.datetime.now_datetime());
		} else {
			frappe.model.set_value(cdt, cdn, "completed_by", "");
			frappe.model.set_value(cdt, cdn, "completed_on", "");
		}

		if (frm.doc.checklist && frm.doc.checklist.length) {
			let done = frm.doc.checklist.filter((item) => item.completed).length;
			let pct = Math.round((done / frm.doc.checklist.length) * 100);
			frm.set_value("progress", pct);
		}
	},
});
