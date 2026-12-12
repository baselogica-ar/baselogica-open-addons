# Copyright 2026 Base Lógica (baselogica.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models

METHODS = [
    ("_bl_exception_payment_term", "Payment terms other than the customer's"),
    (
        "_bl_exception_missing_delivery_method",
        "Order with goods and no delivery method",
    ),
    ("_bl_exception_delivery_method", "Delivery method other than the customer's"),
    ("_bl_exception_purchase_order", "Customer's purchase order missing"),
    ("_bl_exception_urgent", "Urgent order"),
    ("_bl_exception_fractional_quantity", "Goods quantity with decimals"),
    ("_bl_exception_credit_limit", "Customer over its credit limit"),
    ("_bl_exception_salesperson", "Customer without a salesperson"),
    ("_bl_exception_industry", "Customer without an industry"),
    ("_bl_exception_delivery_address", "Delivery address without street or city"),
    ("_bl_exception_form_delivery_method", "Customer without a delivery method"),
]


class ExceptionRule(models.Model):
    _inherit = "exception.rule"

    method = fields.Selection(
        selection_add=METHODS,
        ondelete={method: "cascade" for method, _label in METHODS},
    )
