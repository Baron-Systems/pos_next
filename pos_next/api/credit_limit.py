"""
Strict customer credit limit enforcement.

Any submitted transaction that increases a customer's balance (credit sales
invoice, sales order, payment paid out to the customer) is blocked when the
balance after it would exceed the customer's credit limit.

Unlike ERPNext's own check, there is no bypass for the Credit Controller role,
and the check runs in `validate` on submit so the user always gets the same
clear message before anything is posted.
"""

import frappe
from frappe import _
from frappe.utils import flt


def _get_limit_and_balance(customer, company):
	from erpnext.selling.doctype.customer.customer import get_credit_limit, get_customer_outstanding

	credit_limit = flt(get_credit_limit(customer, company))
	if credit_limit <= 0:
		return 0, 0
	return credit_limit, flt(get_customer_outstanding(customer, company))


def _enforce(customer, company, increase, currency=None):
	"""Throw if the customer's balance + increase exceeds the credit limit."""
	if not customer or not company or flt(increase) <= 0.005:
		return

	credit_limit, balance = _get_limit_and_balance(customer, company)
	if not credit_limit:
		return

	projected = flt(balance + flt(increase), 2)
	if projected > credit_limit + 0.005:
		currency = currency or frappe.get_cached_value("Company", company, "default_currency")
		frappe.throw(
			_(
				"Cannot exceed the credit limit for customer {0}. Credit limit: {1}, current balance: {2}, balance after this transaction: {3}"
			).format(
				frappe.bold(customer),
				frappe.format_value(credit_limit, {"fieldtype": "Currency", "options": currency}),
				frappe.format_value(balance, {"fieldtype": "Currency", "options": currency}),
				frappe.format_value(projected, {"fieldtype": "Currency", "options": currency}),
			),
			title=_("Credit Limit Exceeded"),
		)


def validate_sales_invoice(doc, method=None):
	if doc.docstatus != 1:
		return
	check_sales_invoice(doc)


def check_sales_invoice(doc):
	"""Credit limit check for a Sales Invoice about to be submitted."""
	if doc.is_return:
		return

	# Unpaid part of this invoice is the new debt (in company currency).
	# Computed from the payment rows so it is correct even when the POS
	# submits with validate skipped (stale outstanding_amount).
	conversion_rate = flt(doc.conversion_rate) or 1
	total = flt(doc.rounded_total) or flt(doc.grand_total)
	paid = sum(flt(p.amount) for p in doc.get("payments") or []) if doc.get("is_pos") else flt(doc.paid_amount)
	paid -= flt(doc.get("change_amount"))
	unpaid = total - paid - flt(doc.get("write_off_amount")) - flt(doc.get("total_advance"))
	increase = unpaid * conversion_rate

	# Items billed from a Sales Order are already counted in the customer's
	# balance as unbilled order amount; don't count them twice
	so_net = sum(flt(d.base_net_amount) for d in doc.get("items") if d.get("sales_order"))
	if so_net and flt(doc.base_net_total):
		increase -= so_net * flt(doc.base_grand_total) / flt(doc.base_net_total)

	_enforce(doc.customer, doc.company, increase, doc.get("company_currency"))


def validate_sales_order(doc, method=None):
	if doc.docstatus != 1:
		return
	check_sales_order(doc)


def check_sales_order(doc):
	"""Credit limit check for a Sales Order about to be submitted."""

	# ERPNext semantic: "bypass credit limit check at Sales Order" moves the
	# check to the invoice
	bypass = frappe.db.get_value(
		"Customer Credit Limit",
		{"parent": doc.customer, "parenttype": "Customer", "company": doc.company},
		"bypass_credit_limit_check",
	)
	if bypass:
		return

	increase = flt(doc.base_grand_total) - flt(doc.get("advance_paid"))
	_enforce(doc.customer, doc.company, increase, doc.get("company_currency"))


def validate_payment_entry(doc, method=None):
	# Paying money out to a customer increases what the customer owes
	if doc.docstatus != 1 or doc.party_type != "Customer" or doc.payment_type != "Pay":
		return

	_enforce(doc.party, doc.company, flt(doc.base_paid_amount))
