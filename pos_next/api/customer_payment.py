# Copyright (c) 2025, BrainWise and contributors
# For license information, please see license.txt

"""Customer Payment API - Financial summary, outstanding invoices, and payment creation from POS."""

import frappe
from frappe import _
from frappe.utils import cint, flt, nowdate
from erpnext.accounts.utils import get_outstanding_invoices as erpnext_get_outstanding_invoices
from erpnext.accounts.doctype.payment_entry.payment_entry import get_outstanding_reference_documents


@frappe.whitelist()
def get_customer_financial_summary(customer, company=None):
    if not customer:
        frappe.throw(_("Customer is required"))

    params = {"customer": customer, "docstatus": 1}
    cc = "AND company = %(company)s" if company else ""
    if company:
        params["company"] = company

    total_sales = flt(frappe.db.sql("""
        SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Invoice`
        WHERE customer=%(customer)s AND docstatus=%(docstatus)s {cc}
    """.format(cc=cc), params)[0][0])

    total_payments = flt(frappe.db.sql("""
        SELECT COALESCE(SUM(paid_amount), 0) FROM `tabPayment Entry`
        WHERE party=%(customer)s AND party_type='Customer'
        AND docstatus=1 AND payment_type='Receive' {cc}
    """.format(cc=cc), params)[0][0])

    # Get Outstanding Balance from General Ledger (دفتر الأستاذ العام)
    # This matches the balance shown in Financial Reports > General Ledger
    outstanding_balance = get_general_ledger_balance(customer, company)

    unpaid_count = frappe.db.sql("""
        SELECT COUNT(*) FROM `tabSales Invoice`
        WHERE customer=%(customer)s AND docstatus=%(docstatus)s
        AND outstanding_amount > 0 {cc}
    """.format(cc=cc), params)[0][0]

    currency = frappe.db.get_value("Company", company, "default_currency") if company else \
        frappe.db.get_single_value("Global Defaults", "default_currency")

    return {
        "total_sales": total_sales,
        "total_payments": total_payments,
        "outstanding_balance": outstanding_balance,
        "unpaid_invoice_count": unpaid_count,
        "currency": currency,
    }


def get_general_ledger_balance(customer, company=None):
    """Get customer balance from General Ledger (GL Entry).
    
    This calculates the actual party balance from GL Entries which matches
    the balance shown in Financial Reports > General Ledger (دفتر الأستاذ العام).
    """
    # Get the receivable account for the customer
    receivable_account = None
    if company:
        receivable_account = frappe.db.get_value(
            "Company", company, "default_receivable_account"
        )
    
    # Build GL Entry query
    gl_filters = {
        "party_type": "Customer",
        "party": customer,
        "is_cancelled": 0
    }
    if company:
        gl_filters["company"] = company
    if receivable_account:
        gl_filters["account"] = receivable_account
    
    # Calculate balance: SUM(debit) - SUM(credit)
    result = frappe.db.sql("""
        SELECT 
            COALESCE(SUM(debit), 0) - COALESCE(SUM(credit), 0) as balance
        FROM `tabGL Entry`
        WHERE party_type = %(party_type)s 
        AND party = %(party)s 
        AND is_cancelled = %(is_cancelled)s
        {company_filter}
        {account_filter}
    """.format(
        company_filter="AND company = %(company)s" if company else "",
        account_filter="AND account = %(account)s" if receivable_account else ""
    ), gl_filters)
    
    balance = flt(result[0][0]) if result else 0
    
    # Return actual balance from General Ledger
    # Positive = customer owes (debit balance)
    # Negative = customer overpaid (credit balance - we owe them)
    return balance


@frappe.whitelist()
def get_all_invoices(customer, company=None, limit=300):
    """Get all invoices for customer (paid and unpaid)."""
    if not customer:
        frappe.throw(_("Customer is required"))
    filters = {"customer": customer, "docstatus": 1}
    if company:
        filters["company"] = company
    invoices = frappe.get_all("Sales Invoice", filters=filters,
        fields=["name", "posting_date", "due_date", "grand_total", "outstanding_amount", "status", "currency", "customer_name"],
        order_by="posting_date desc", limit=limit)
    return invoices


@frappe.whitelist()
def get_outstanding_invoices(customer, company=None, limit=300):
    if not customer:
        frappe.throw(_("Customer is required"))
    filters = {"customer": customer, "docstatus": 1, "outstanding_amount": [">", 0]}
    if company:
        filters["company"] = company
    invoices = frappe.get_all("Sales Invoice", filters=filters,
        fields=["name", "company", "posting_date", "due_date", "grand_total", "outstanding_amount", "status", "currency", "customer_name"],
        order_by="posting_date desc", limit=limit)

    if not invoices:
        return []

    # Resolve company to fetch the receivable account
    if not company:
        company = invoices[0].get("company") or \
            frappe.defaults.get_user_default("Company") or \
            frappe.db.get_single_value("Global Defaults", "default_company")

    if company:
        receivable_account = frappe.db.get_value("Company", company, "default_receivable_account")
        if receivable_account:
            ple_invoices = erpnext_get_outstanding_invoices(
                party_type="Customer",
                party=customer,
                account=[receivable_account],
                limit=limit,
            )
            ple_lookup = {d.voucher_no: d.outstanding_amount for d in ple_invoices}
            updated = []
            for inv in invoices:
                ple_outstanding = ple_lookup.get(inv.name)
                if ple_outstanding is not None:
                    if flt(ple_outstanding) > 0:
                        inv.outstanding_amount = flt(ple_outstanding)
                        updated.append(inv)
                else:
                    # PLE has no record; keep SI value but ensure it's still > 0
                    if flt(inv.outstanding_amount) > 0:
                        updated.append(inv)
            invoices = updated

    return invoices


@frappe.whitelist()
def get_recent_payments(customer, company=None, limit=10):
    if not customer:
        frappe.throw(_("Customer is required"))

    filters = {"party": customer, "party_type": "Customer", "docstatus": 1, "payment_type": "Receive"}
    if company:
        filters["company"] = company

    payments = frappe.get_all("Payment Entry", filters=filters,
        fields=["name", "posting_date", "paid_amount", "mode_of_payment", "reference_no", "remarks"],
        order_by="posting_date desc", limit=limit)

    return payments


def _get_payment_discount_settings(pos_opening_shift, account_field):
    """Return (enabled, discount_account) from POS Settings via the opening shift's POS Profile."""
    if not pos_opening_shift:
        return 0, None
    pos_profile = frappe.db.get_value("POS Opening Shift", pos_opening_shift, "pos_profile")
    if not pos_profile:
        return 0, None
    enabled_field = (
        "enable_customer_payment_discount"
        if account_field == "customer_discount_account"
        else "enable_supplier_payment_discount"
    )
    settings = frappe.db.get_value(
        "POS Settings", {"pos_profile": pos_profile},
        [enabled_field, account_field], as_dict=True,
    ) or {}
    return cint(settings.get(enabled_field)), settings.get(account_field)


def resolve_mode_of_payment(mode_of_payment):
    """Return an existing Mode of Payment name, accepting English/Arabic cash names
    (the POS sends "Cash" by default even when the system names it "نقدي")."""
    if frappe.db.exists("Mode of Payment", mode_of_payment):
        return mode_of_payment

    alternatives = []
    if mode_of_payment == "Cash":
        alternatives = ["نقدي", "كاش", "نقداً"]
    elif mode_of_payment == "نقدي":
        alternatives = ["Cash", "كاش", "نقداً"]

    for alt in alternatives:
        if frappe.db.exists("Mode of Payment", alt):
            return alt

    frappe.throw(_("Mode of Payment {0} does not exist").format(mode_of_payment))


@frappe.whitelist()
def create_customer_payment(customer, company, amount, mode_of_payment="Cash", payment_type="Receive", pos_opening_shift=None, discount_amount=0, note=None):
    if not customer:
        frappe.throw(_("Customer is required"))
    if not company:
        frappe.throw(_("Company is required"))

    # Disabled / frozen customers cannot be transacted from POS
    from pos_next.api.party_status import validate_party_can_transact

    validate_party_can_transact("Customer", customer)

    # POS Profile must allow customer payments (enforced here, not only in the UI)
    from pos_next.api.profile_permissions import validate_profile_operation

    validate_profile_operation("customer_payment", pos_opening_shift)

    amount = flt(amount)
    if amount <= 0:
        frappe.throw(_("Payment amount must be greater than zero"))

    discount_amount = flt(discount_amount)
    discount_account = None
    if discount_amount > 0:
        enabled, discount_account = _get_payment_discount_settings(
            pos_opening_shift, "customer_discount_account"
        )
        if not enabled:
            frappe.throw(_("Payment discount is not enabled in POS Settings"))
        if not discount_account:
            frappe.throw(_("Customer Discount Account is not set in POS Settings"))

    mode_of_payment = resolve_mode_of_payment(mode_of_payment)
    if payment_type not in ("Receive", "Pay"):
        frappe.throw(_("Payment type must be either 'Receive' or 'Pay'"))

    from erpnext.accounts.doctype.sales_invoice.sales_invoice import get_bank_cash_account
    account_info = get_bank_cash_account(mode_of_payment, company)
    if not account_info or not account_info.get("account"):
        frappe.throw(_("Could not determine payment account for {0}").format(mode_of_payment))

    company_doc = frappe.get_cached_doc("Company", company)
    from erpnext.accounts.party import get_party_account

    receivable_account = get_party_account("Customer", customer, company)
    if not receivable_account:
        frappe.throw(_("Receivable Account not set for Customer {0} in Company {1}").format(customer, company))

    pe = frappe.new_doc("Payment Entry")
    pe.payment_type = payment_type
    pe.posting_date = nowdate()
    pe.party_type = "Customer"
    pe.party = customer
    pe.company = company
    pe.mode_of_payment = mode_of_payment
    pe.reference_no = pos_opening_shift or f"POS-PAY-{frappe.generate_hash(length=8)}"
    pe.reference_date = nowdate()
    pe.posa_pos_opening_shift = pos_opening_shift

    if payment_type == "Receive":
        # Receiving from customer - allocate against outstanding invoices
        pe.paid_from = receivable_account
        pe.paid_to = account_info.get("account")
        pe.paid_amount = amount
        pe.received_amount = amount
        pe.remarks = note or _("Payment from POS - {0}").format(mode_of_payment)

        outstanding_invoices = frappe.get_all("Sales Invoice",
            filters={"customer": customer, "company": company, "docstatus": 1, "outstanding_amount": [">", 0]},
            fields=["name", "outstanding_amount", "grand_total", "posting_date"],
            order_by="posting_date asc")

        allocated = []
        if outstanding_invoices:
            # Cash received + discount settles the invoices; the discount
            # is booked via the deductions table below
            remaining = amount + discount_amount
            for inv in outstanding_invoices:
                if remaining <= 0.005:
                    break
                alloc = min(remaining, flt(inv.outstanding_amount))
                if alloc <= 0:
                    continue
                pe.append("references", {
                    "reference_doctype": "Sales Invoice",
                    "reference_name": inv.name,
                    "total_amount": inv.grand_total,
                    "outstanding_amount": inv.outstanding_amount,
                    "allocated_amount": alloc,
                })
                allocated.append({"invoice": inv.name, "amount": alloc})
                remaining -= alloc
    else:
        # Paying to customer - no invoice allocation
        pe.paid_from = account_info.get("account")
        pe.paid_to = receivable_account
        pe.paid_amount = amount
        pe.received_amount = amount
        pe.remarks = note or _("Payment to Customer from POS - {0}").format(mode_of_payment)
        allocated = []

    # Validate outstanding amounts are still current before inserting
    # to prevent "allocated amount > outstanding amount" errors.
    # Use get_outstanding_reference_documents (exactly what PaymentEntry.validate uses)
    # so payment terms are handled correctly and amounts stay in sync.
    if payment_type == "Receive" and pe.get("references"):
        refs_to_remove = []
        uniq_vouchers = {
            (ref.reference_doctype, ref.reference_name)
            for ref in pe.get("references", [])
        }
        vouchers = [
            frappe._dict({"voucher_type": x[0], "voucher_no": x[1]})
            for x in uniq_vouchers
        ]

        if vouchers:
            latest_references = get_outstanding_reference_documents(
                {
                    "posting_date": pe.posting_date,
                    "company": pe.company,
                    "party_type": pe.party_type,
                    "payment_type": pe.payment_type,
                    "party": pe.party,
                    "party_account": pe.paid_from,
                    "get_outstanding_invoices": True,
                    "get_orders_to_be_billed": True,
                    "vouchers": vouchers,
                    "book_advance_payments_in_separate_party_account": pe.book_advance_payments_in_separate_party_account,
                },
                validate=True,
            )

            latest_lookup = {}
            for d in latest_references:
                d = frappe._dict(d)
                latest_lookup.setdefault((d.voucher_type, d.voucher_no), frappe._dict())[d.payment_term] = d

            for ref in pe.get("references", []):
                latest = latest_lookup.get((ref.reference_doctype, ref.reference_name)) or frappe._dict()
                latest = latest.get(ref.payment_term) or latest.get(None)

                if not latest:
                    refs_to_remove.append(ref)
                    continue

                if flt(ref.allocated_amount) > 0 and flt(ref.allocated_amount) > flt(latest.outstanding_amount):
                    ref.allocated_amount = flt(latest.outstanding_amount)
                    ref.outstanding_amount = flt(latest.outstanding_amount)

                if flt(ref.allocated_amount) <= 0.01:
                    refs_to_remove.append(ref)

            for ref in refs_to_remove:
                pe.references.remove(ref)

    # Book the full cash discount through the deductions table. Whatever
    # (cash + discount) does not settle open invoices is kept by ERPNext as
    # unallocated (advance) credit for the customer, so the discount is
    # always accepted even when there are no / not enough open invoices.
    if discount_amount > 0 and payment_type == "Receive":
        pe.append("deductions", {
            "account": discount_account,
            "cost_center": pe.cost_center or company_doc.cost_center,
            "amount": discount_amount,
        })

    if note:
        pe.custom_remarks = 1

    pe.flags.ignore_permissions = True
    pe.insert()
    pe.submit()
    frappe.db.commit()

    summary = get_customer_financial_summary(customer, company)
    return {
        "payment_entry": pe.name,
        "allocated_invoices": allocated,
        "updated_summary": summary,
    }


@frappe.whitelist()
def get_invoice_items(invoice_name):
    """Get items for a specific Sales Invoice."""
    if not invoice_name:
        frappe.throw(_("Invoice name is required"))
    if not frappe.db.exists("Sales Invoice", invoice_name):
        frappe.throw(_("Invoice {0} not found").format(invoice_name))
    return frappe.get_all("Sales Invoice Item",
        filters={"parent": invoice_name},
        fields=["item_code", "item_name", "qty", "rate", "amount", "uom", "description"],
        order_by="idx asc")


@frappe.whitelist()
def get_customer_statement(customer, company=None, limit=300):
    """Get customer statement: sales invoices and payments, sorted chronologically."""
    if not customer:
        frappe.throw(_("Customer is required"))

    inv_filters = {"customer": customer, "docstatus": 1}
    if company:
        inv_filters["company"] = company
    invoices = frappe.get_all(
        "Sales Invoice",
        filters=inv_filters,
        fields=["name", "posting_date", "posting_time", "due_date", "grand_total", "outstanding_amount", "status", "currency", "customer_name", "is_return", "creation"],
        order_by="posting_date asc, name asc",
        limit=limit,
    )
    for inv in invoices:
        inv["type"] = "invoice"
        inv["items"] = frappe.get_all(
            "Sales Invoice Item",
            filters={"parent": inv.name},
            fields=["name", "item_code", "item_name", "qty", "rate", "amount", "uom", "description"],
            order_by="idx asc",
        )

    pay_filters = {"party": customer, "party_type": "Customer", "docstatus": 1}
    if company:
        pay_filters["company"] = company
    payments = frappe.get_all(
        "Payment Entry",
        filters=pay_filters,
        fields=["name", "posting_date", "paid_amount", "mode_of_payment", "reference_no", "payment_type", "remarks", "creation"],
        order_by="posting_date asc, name asc",
        limit=limit,
    )
    for pay in payments:
        pay["type"] = "payment"

    combined = sorted(invoices + payments, key=lambda x: (x.posting_date or "0000-00-00", x.name), reverse=True)
    return combined
