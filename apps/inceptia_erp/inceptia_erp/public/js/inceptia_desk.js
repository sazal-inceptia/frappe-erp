(() => {
	function apply_accountant_mode() {
		if (!window.frappe?.boot?.inceptia_accountant_only) return;
		document.body?.classList.add("inceptia-accountant-only");
		const path = window.location.pathname.replace(/\/+$/, "");
		if (path === "/desk" || path === "/app") {
			frappe.set_route("/desk/quickbooks-accounting");
		}
	}

	$(document).on("startup", apply_accountant_mode);
	if (window.frappe?.router?.on) {
		frappe.router.on("change", apply_accountant_mode);
	}
	$(apply_accountant_mode);
})();
