(() => {
	function patch_accountant_search() {
		if (window.__inceptia_search_patched) return;
		const utils = window.frappe?.search?.utils;
		if (!utils) return;
		window.__inceptia_search_patched = true;

		const allowed = new Set(frappe.boot.inceptia_allowed_search_doctypes || []);

		const orig_get_doctypes = utils.get_doctypes?.bind(utils);
		if (orig_get_doctypes) {
			utils.get_doctypes = (keywords) =>
				orig_get_doctypes(keywords).filter((r) => allowed.has(r.match));
		}

		const orig_get_creatables = utils.get_creatables?.bind(utils);
		if (orig_get_creatables) {
			utils.get_creatables = (keywords) =>
				orig_get_creatables(keywords).filter((r) => allowed.has(r.match));
		}

		const orig_get_search_in_list = utils.get_search_in_list?.bind(utils);
		if (orig_get_search_in_list) {
			utils.get_search_in_list = (keywords) =>
				orig_get_search_in_list(keywords).filter(
					(r) => Array.isArray(r.route) && allowed.has(r.route[1])
				);
		}

		const orig_get_workspaces = utils.get_workspaces?.bind(utils);
		if (orig_get_workspaces) {
			utils.get_workspaces = (keywords) =>
				orig_get_workspaces(keywords).filter(
					(r) => r.match === "Accounting Hub"
				);
		}

		utils.get_pages = () => [];
		utils.get_dashboards = () => [];
	}

	function apply_accountant_mode() {
		if (!window.frappe?.boot?.inceptia_accountant_only) return;
		document.body?.classList.add("inceptia-accountant-only");
		patch_accountant_search();
		const path = window.location.pathname.replace(/\/+$/, "");
		if (path === "/desk" || path === "/app" || path.startsWith("/desk/quickbooks-accounting")) {
			frappe.set_route("/desk/accounting-hub");
		}
	}

	$(document).on("startup", apply_accountant_mode);
	if (window.frappe?.router?.on) {
		frappe.router.on("change", apply_accountant_mode);
	}
	$(apply_accountant_mode);
})();
