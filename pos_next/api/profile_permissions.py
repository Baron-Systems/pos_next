"""
Server-side enforcement of the POS "allow" settings.

The POS screen hides buttons for operations the POS Profile / POS Settings do
not allow, but hidden buttons are not a guarantee (stale cached UI, offline
invoices queued before a setting changed, direct API calls). Every sensitive
POS operation calls one of the checks below so the setting is enforced on the
server as well.
"""

import frappe
from frappe import _
from frappe.utils import cint, flt

# Settings stored on POS Settings (one record per POS Profile)
POS_SETTINGS_FLAGS = (
	"allow_credit_sale",
	"allow_partial_payment",
	"allow_return",
	"allow_return_without_invoice",
)

# Settings stored on POS Profile
POS_PROFILE_FLAGS = {
	"allow_customer_payment": "allow_customer_payment",
	"allow_supplier_payment": "allow_supplier_payment",
	"allow_shift_expense": "posa_allow_shift_expense",
}

AMOUNT_TOLERANCE = 0.01


def get_user_open_shift(user=None):
	"""Return the user's open POS Opening Shift as {name, pos_profile}, or None."""
	return frappe.db.get_value(
		"POS Opening Shift",
		{"user": user or frappe.session.user, "status": "Open", "docstatus": 1},
		["name", "pos_profile"],
		as_dict=True,
		order_by="creation desc",
	)


def get_profile_flags(pos_profile):
	"""Return the allow-flags of a POS Profile (missing settings count as not allowed,
	the same defaults the POS screen uses)."""
	flags = {key: 0 for key in POS_SETTINGS_FLAGS}
	flags.update({key: 0 for key in POS_PROFILE_FLAGS})
	if not pos_profile:
		return flags

	settings_fields = [f for f in POS_SETTINGS_FLAGS if frappe.db.has_column("POS Settings", f)]
	if settings_fields:
		values = frappe.db.get_value(
			"POS Settings", {"pos_profile": pos_profile}, settings_fields, as_dict=True
		) or {}
		for field in settings_fields:
			flags[field] = cint(values.get(field))

	profile_fields = {
		key: column
		for key, column in POS_PROFILE_FLAGS.items()
		if frappe.db.has_column("POS Profile", column)
	}
	if profile_fields:
		values = frappe.db.get_value(
			"POS Profile", pos_profile, list(profile_fields.values()), as_dict=True
		) or {}
		for key, column in profile_fields.items():
			flags[key] = cint(values.get(column))

	return flags


def _resolve_shift_profile(pos_opening_shift=None):
	"""Profile of the given shift (when it is the user's own open shift) or of
	the user's open shift. Throws when the user has no open shift."""
	if pos_opening_shift:
		shift = frappe.db.get_value(
			"POS Opening Shift",
			pos_opening_shift,
			["name", "pos_profile", "user", "status", "docstatus"],
			as_dict=True,
		)
		if (
			shift
			and shift.user == frappe.session.user
			and shift.status == "Open"
			and cint(shift.docstatus) == 1
		):
			return shift.pos_profile

	shift = get_user_open_shift()
	if not shift:
		frappe.throw(_("No open POS shift. Please open a shift first."), title=_("Not Allowed"))
	return shift.pos_profile


def _not_allowed(message):
	frappe.throw(message, frappe.PermissionError, title=_("Not Allowed"))


def validate_profile_operation(operation, pos_opening_shift=None):
	"""Check a non-invoice POS operation against the user's open shift profile.

	operation: "customer_payment" | "supplier_payment" | "shift_expense" | "transfer"
	"""
	pos_profile = _resolve_shift_profile(pos_opening_shift)

	# Transfers have no allow-setting: an open shift is enough
	if operation == "transfer":
		return

	flags = get_profile_flags(pos_profile)
	if operation == "customer_payment" and not flags["allow_customer_payment"]:
		_not_allowed(_("Customer payments are not allowed in this POS Profile"))
	elif operation == "supplier_payment" and not flags["allow_supplier_payment"]:
		_not_allowed(_("Supplier payments are not allowed in this POS Profile"))
	elif operation == "shift_expense" and not flags["allow_shift_expense"]:
		_not_allowed(_("Shift expenses are not allowed in this POS Profile"))


def validate_invoice_operation(invoice_doc, redeemed_customer_credit=0):
	"""Check a POS Sales Invoice about to be submitted against its POS Profile:
	returns, and credit / partial sales (an unpaid balance left on the invoice)."""
	if invoice_doc.doctype != "Sales Invoice":
		return

	pos_profile = invoice_doc.get("pos_profile")
	if not pos_profile:
		shift = get_user_open_shift()
		pos_profile = shift.pos_profile if shift else None
	if not pos_profile:
		return

	flags = get_profile_flags(pos_profile)

	if cint(invoice_doc.get("is_return")):
		if not flags["allow_return"]:
			_not_allowed(_("Returns are not allowed in this POS Profile"))
		if not invoice_doc.get("return_against") and not flags["allow_return_without_invoice"]:
			_not_allowed(_("Returns without an invoice are not allowed in this POS Profile"))
		return

	total = flt(invoice_doc.get("rounded_total")) or flt(invoice_doc.get("grand_total"))
	if total <= 0:
		return

	paid = sum(flt(p.amount) for p in invoice_doc.get("payments") or [])
	paid += flt(redeemed_customer_credit)  # paid from the customer's own credit balance
	paid -= flt(invoice_doc.get("change_amount"))
	unpaid = total - paid - flt(invoice_doc.get("write_off_amount")) - flt(invoice_doc.get("total_advance"))

	if unpaid <= AMOUNT_TOLERANCE:
		return

	if paid <= AMOUNT_TOLERANCE:
		# Nothing paid: full credit sale
		if not flags["allow_credit_sale"]:
			_not_allowed(_("Credit sales are not allowed in this POS Profile"))
	elif not (flags["allow_partial_payment"] or flags["allow_credit_sale"]):
		_not_allowed(_("Partial payments are not allowed in this POS Profile"))
