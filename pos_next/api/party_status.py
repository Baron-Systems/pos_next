"""
Party (Customer / Supplier) status checks for POS transactions.

- Disabled parties are hidden from POS lists and can never be transacted.
- Frozen parties stay visible in POS, but every POS transaction on them is
  blocked until a manager reviews the account.
"""

import frappe
from frappe import _
from frappe.utils import cint


def validate_party_can_transact(party_type, party):
	"""Throw if the Customer/Supplier is disabled or frozen."""
	if not party or party_type not in ("Customer", "Supplier"):
		return

	status = frappe.db.get_value(party_type, party, ["disabled", "is_frozen"], as_dict=True)
	if not status:
		return

	label = _(party_type)
	if cint(status.disabled):
		frappe.throw(
			_("{0} {1} is disabled. Please contact the manager.").format(label, party),
			title=_("Disabled"),
		)
	if cint(status.is_frozen):
		frappe.throw(
			_("{0} {1} is frozen. Please contact the manager.").format(label, party),
			title=_("Frozen"),
		)


def validate_party_creation_allowed(party_type):
	"""Throw if the user's open POS shift profile forbids creating this party type."""
	fieldname = {
		"Customer": "posa_allow_create_customer",
		"Supplier": "posa_allow_create_supplier",
	}.get(party_type)
	if not fieldname or not frappe.db.has_column("POS Profile", fieldname):
		return

	pos_profile = frappe.db.get_value(
		"POS Opening Shift",
		{"user": frappe.session.user, "status": "Open", "docstatus": 1},
		"pos_profile",
		order_by="creation desc",
	)
	if not pos_profile:
		return

	allowed = frappe.db.get_value("POS Profile", pos_profile, fieldname)
	if allowed is not None and not cint(allowed):
		if party_type == "Customer":
			frappe.throw(_("Creating customers is not allowed in this POS Profile"), frappe.PermissionError)
		frappe.throw(_("Creating suppliers is not allowed in this POS Profile"), frappe.PermissionError)
