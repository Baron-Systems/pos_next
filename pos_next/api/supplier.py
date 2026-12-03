# Copyright (c) 2025, BrainWise and contributors
# For license information, please see license.txt

"""Supplier API - Create supplier and payment from POS."""

import frappe
from frappe import _
from frappe.utils import cint, flt, nowdate


@frappe.whitelist()
def create_supplier(supplier_name, mobile_no=None, email_id=None, supplier_group=None, supplier_type="Company"):
    """Create a new Supplier."""
    from pos_next.api.party_status import validate_party_creation_allowed

    validate_party_creation_allowed("Supplier")
    if not supplier_name:
        frappe.throw(_("Supplier Name is required"))

    # Check if supplier already exists
    existing = frappe.db.get_value("Supplier", {"supplier_name": supplier_name}, "name")
    if existing:
        frappe.throw(_("Supplier '{0}' already exists").format(supplier_name))

    # Resolve supplier_group: use provided, or fallback to first valid leaf group
    if not supplier_group or not frappe.db.exists("Supplier Group", supplier_group):
        supplier_group = frappe.db.get_value(
            "Supplier Group", {"is_group": 0}, "name", order_by="name asc"
        ) or "All Supplier Groups"

    supplier = frappe.get_doc({
        "doctype": "Supplier",
        "supplier_name": supplier_name,
        "supplier_group": supplier_group,
        "supplier_type": supplier_type,
        "mobile_no": mobile_no,
        "email_id": email_id,
    })
    supplier.insert(ignore_permissions=True)
    supplier.reload()

    return {
        "name": supplier.name,
        "supplier_name": supplier.supplier_name,
        "mobile_no": supplier.mobile_no,
    }


@frappe.whitelist()
def get_supplier_financial_summary(supplier, company=None):
    """Get supplier financial summary."""
    if not supplier:
        frappe.throw(_("Supplier is required"))

    params = {"supplier": supplier, "docstatus": 1}
    cc = "AND company = %(company)s" if company else ""
    if company:
        params["company"] = company

    total_purchases = flt(frappe.db.sql("""
        SELECT COALESCE(SUM(grand_total), 0) FROM `tabPurchase Invoice`
        WHERE supplier=%(supplier)s AND docstatus=%(docstatus)s {cc}
    """.format(cc=cc), params)[0][0])

    total_payments = flt(frappe.db.sql("""
        SELECT COALESCE(SUM(paid_amount), 0) FROM `tabPayment Entry`
        WHERE party=%(supplier)s AND party_type='Supplier'
        AND docstatus=1 AND payment_type='Pay' {cc}
    """.format(cc=cc), params)[0][0])

    # Outstanding balance from GL
    outstanding_balance = get_supplier_gl_balance(supplier, company)

    currency = frappe.db.get_value("Company", company, "default_currency") if company else \
        frappe.db.get_single_value("Global Defaults", "default_currency")

    return {
        "total_purchases": total_purchases,
        "total_payments": total_payments,
        "outstanding_balance": outstanding_balance,
        "currency": currency,
    }


def get_supplier_gl_balance(supplier, company=None):
    """Get supplier balance from General Ledger."""
    payable_account = None
    if company:
        payable_account = frappe.db.get_value("Company", company, "default_payable_account")

    gl_filters = {
        "party_type": "Supplier",
        "party": supplier,
        "is_cancelled": 0
    }
    if company:
        gl_filters["company"] = company
    if payable_account:
        gl_filters["account"] = payable_account

    result = frappe.db.sql("""
        SELECT COALESCE(SUM(credit), 0) - COALESCE(SUM(debit), 0) as balance
        FROM `tabGL Entry`
        WHERE party_type = %(party_type)s
        AND party = %(party)s
        AND is_cancelled = %(is_cancelled)s
        {company_filter}
        {account_filter}
    """.format(
        company_filter="AND company = %(company)s" if company else "",
        account_filter="AND account = %(account)s" if payable_account else ""
    ), gl_filters)

    return flt(result[0][0]) if result else 0


@frappe.whitelist()
def create_supplier_payment(supplier, company, amount, mode_of_payment="Cash", payment_type="Pay", pos_opening_shift=None, discount_amount=0, note=None):
    """Create a Payment Entry for a supplier."""
    if not supplier:
        frappe.throw(_("Supplier is required"))
    if not company:
        frappe.throw(_("Company is required"))

    amount = flt(amount)
    if amount <= 0:
        frappe.throw(_("Amount must be greater than zero"))

    # Disabled / frozen suppliers cannot be transacted from POS
    from pos_next.api.party_status import validate_party_can_transact

    validate_party_can_transact("Supplier", supplier)

    # POS Profile must allow supplier payments (enforced here, not only in the UI)
    from pos_next.api.profile_permissions import validate_profile_operation

    validate_profile_operation("supplier_payment", pos_opening_shift)

    discount_amount = flt(discount_amount)
    discount_account = None
    if discount_amount > 0:
        pos_profile = frappe.db.get_value("POS Opening Shift", pos_opening_shift, "pos_profile") if pos_opening_shift else None
        settings = frappe.db.get_value(
            "POS Settings", {"pos_profile": pos_profile},
            ["enable_supplier_payment_discount", "supplier_discount_account"], as_dict=True,
        ) or {}
        if not cint(settings.get("enable_supplier_payment_discount")):
            frappe.throw(_("Payment discount is not enabled in POS Settings"))
        discount_account = settings.get("supplier_discount_account")
        if not discount_account:
            frappe.throw(_("Supplier Discount Account is not set in POS Settings"))

    # Get the supplier's payable account (party -> supplier group -> company default)
    from erpnext.accounts.party import get_party_account

    payable_account = get_party_account("Supplier", supplier, company)
    if not payable_account:
        frappe.throw(_("Payable Account not set for Supplier {0} in Company {1}").format(supplier, company))

    # Accept English/Arabic cash names, same as customer payments
    from pos_next.api.customer_payment import resolve_mode_of_payment

    mode_of_payment = resolve_mode_of_payment(mode_of_payment)

    # Get mode of payment account
    mode_account = frappe.db.get_value("Mode of Payment Account", {"parent": mode_of_payment, "company": company}, "default_account")
    if not mode_account:
        # Fallback: try to get from mode of payment itself or use cash account
        mode_account = frappe.db.get_value("Company", company, "default_cash_account")
    if not mode_account:
        frappe.throw(_("Payment account not found for mode of payment {0}").format(mode_of_payment))

    pe = frappe.get_doc({
        "doctype": "Payment Entry",
        "payment_type": payment_type,
        "party_type": "Supplier",
        "party": supplier,
        "company": company,
        "paid_amount": amount,
        "received_amount": amount,
        "paid_from": mode_account if payment_type == "Pay" else payable_account,
        "paid_to": payable_account if payment_type == "Pay" else mode_account,
        "mode_of_payment": mode_of_payment,
        "posting_date": nowdate(),
        "reference_no": pos_opening_shift or f"POS-SUP-{frappe.generate_hash(length=8)}",
        "reference_date": nowdate(),
        "pos_opening_shift": pos_opening_shift,
        "remarks": note or _("Payment to Supplier from POS - {0}").format(mode_of_payment),
    })

    # Allocate against outstanding purchase invoices so a cash discount
    # can be booked correctly through the deductions table
    if payment_type == "Pay":
        # Read outstanding from the Payment Ledger (same source ERPNext validates
        # against) instead of Purchase Invoice.outstanding_amount, which may be
        # stale or booked against a different payable account
        from erpnext.accounts.doctype.payment_entry.payment_entry import (
            get_outstanding_reference_documents,
        )

        outstanding_refs = get_outstanding_reference_documents(
            {
                "posting_date": nowdate(),
                "company": company,
                "party_type": "Supplier",
                "party": supplier,
                "payment_type": "Pay",
                "party_account": payable_account,
                "get_outstanding_invoices": True,
            },
            validate=True,
        ) or []
        outstanding_invoices = sorted(
            (
                frappe._dict(d) for d in outstanding_refs
                if d.get("voucher_type") == "Purchase Invoice" and flt(d.get("outstanding_amount")) > 0
            ),
            key=lambda d: (str(d.get("posting_date") or ""), d.voucher_no),
        )

        remaining = amount + discount_amount
        for inv in outstanding_invoices:
            if remaining <= 0.005:
                break
            alloc = min(remaining, flt(inv.outstanding_amount))
            if alloc <= 0:
                continue
            pe.append("references", {
                "reference_doctype": "Purchase Invoice",
                "reference_name": inv.voucher_no,
                "payment_term": inv.get("payment_term"),
                "total_amount": inv.invoice_amount,
                "outstanding_amount": inv.outstanding_amount,
                "allocated_amount": alloc,
            })
            remaining -= alloc

        # Discount received from supplier is income: negative deduction.
        # Whatever (cash + discount) does not settle open purchase invoices is
        # kept by ERPNext as unallocated (advance) amount, so the full discount
        # is always accepted.
        if discount_amount > 0:
            pe.append("deductions", {
                "account": discount_account,
                "cost_center": pe.cost_center or frappe.db.get_value("Company", company, "cost_center"),
                "amount": -discount_amount,
            })

    if note:
        pe.custom_remarks = 1

    pe.insert(ignore_permissions=True)
    pe.submit()

    return {
        "payment_entry": pe.name,
        "amount": amount,
        "supplier": supplier,
    }


@frappe.whitelist()
def get_supplier_statement(supplier, company=None, limit=300):
    """Get supplier statement: purchase invoices and payments, sorted chronologically."""
    if not supplier:
        frappe.throw(_("Supplier is required"))

    inv_filters = {"supplier": supplier, "docstatus": 1}
    if company:
        inv_filters["company"] = company
    invoices = frappe.get_all(
        "Purchase Invoice",
        filters=inv_filters,
        fields=["name", "posting_date", "posting_time", "due_date", "grand_total", "outstanding_amount", "status", "currency", "supplier_name", "is_return", "creation"],
        order_by="posting_date asc, name asc",
        limit=limit,
    )
    for inv in invoices:
        inv["type"] = "invoice"
        inv["items"] = frappe.get_all(
            "Purchase Invoice Item",
            filters={"parent": inv.name},
            fields=["name", "item_code", "item_name", "qty", "rate", "amount", "uom", "description"],
            order_by="idx asc",
        )

    pay_filters = {"party": supplier, "party_type": "Supplier", "docstatus": 1}
    if company:
        pay_filters["company"] = company
    payments = frappe.get_all(
        "Payment Entry",
        filters=pay_filters,
        fields=["name", "posting_date", "paid_amount", "mode_of_payment", "reference_no", "payment_type", "remarks", "creation"],
        order_by="posting_date asc, name asc",
        limit=limit,
    )
    # Cash discount booked through the deductions table (stored as negative)
    discount_map = {}
    if payments:
        for d in frappe.get_all(
            "Payment Entry Deduction",
            filters={"parent": ["in", [p.name for p in payments]], "parenttype": "Payment Entry"},
            fields=["parent", "amount"],
        ):
            discount_map[d.parent] = discount_map.get(d.parent, 0) + flt(d.amount)

    for pay in payments:
        pay["type"] = "payment"
        pay["discount_amount"] = abs(discount_map.get(pay.name, 0))

    combined = sorted(invoices + payments, key=lambda x: (x.posting_date or "0000-00-00", x.name), reverse=True)
    return combined
