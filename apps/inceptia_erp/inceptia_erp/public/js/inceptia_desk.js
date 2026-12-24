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
		const is_accountant_only = Boolean(window.frappe?.boot?.inceptia_accountant_only);
		const default_route =
			window.frappe?.boot?.inceptia_default_route ||
			(is_accountant_only ? "/desk/accounting-hub" : null);

		if (is_accountant_only) {
			document.body?.classList.add("inceptia-accountant-only");
			patch_accountant_search();
		}

		if (!default_route) return;

		const path = window.location.pathname.replace(/\/+$/, "");
		if (
			path === "" ||
			path === "/desk" ||
			path === "/app" ||
			path === "/desk/desktop" ||
			path === "/desk/home" ||
			path.startsWith("/desk/quickbooks-accounting")
		) {
			frappe.set_route(default_route);
		}
	}

	function clear_stale_desktop_route() {
		const default_route =
			window.frappe?.boot?.inceptia_default_route ||
			(window.frappe?.boot?.inceptia_accountant_only ? "/desk/accounting-hub" : null);
		if (!default_route) return;

		try {
			const last = (localStorage.getItem("session_last_route") || "").replace(/\/+$/, "");
			const path = window.location.pathname.replace(/\/+$/, "");
			if (
				path === "/desk/accounting-hub" ||
				last === "" ||
				last === "/" ||
				last === "desktop" ||
				last === "/desk" ||
				last === "/app" ||
				last === "/desk/desktop" ||
				last === "/desk/home" ||
				last === "Workspaces/Accounting" ||
				last.startsWith("quickbooks-accounting") ||
				last.startsWith("/desk/quickbooks-accounting")
			) {
				localStorage.removeItem("session_last_route");
			}
		} catch (e) {
			// ignore storage access errors
		}
	}

	clear_stale_desktop_route();

	$(document).on("startup", apply_accountant_mode);
	if (window.frappe?.router?.on) {
		frappe.router.on("change", apply_accountant_mode);
	}
	$(apply_accountant_mode);
})();
