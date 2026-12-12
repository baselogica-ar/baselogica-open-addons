# Copyright 2026 Base Lógica (baselogica.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models

METHODS = [
    ("_bl_exception_payment_term", "Payment terms other than the form's"),
    (
        "_bl_exception_missing_delivery_method",
        "Goods without delivery method",
    ),
    ("_bl_exception_delivery_method", "Delivery method other than the form's"),
    ("_bl_exception_purchase_order", "Purchase order missing"),
    ("_bl_exception_urgent", "Urgent order"),
    ("_bl_exception_fractional_quantity", "Goods quantity with decimals"),
    ("_bl_exception_credit_limit", "Credit limit exceeded"),
    ("_bl_exception_salesperson", "Form without salesperson"),
    ("_bl_exception_industry", "Form without industry"),
    ("_bl_exception_delivery_address", "Delivery without street or city"),
    ("_bl_exception_form_delivery_method", "Form without delivery method"),
]


class ExceptionRule(models.Model):
    _inherit = "exception.rule"

    method = fields.Selection(
        selection_add=METHODS,
        ondelete={method: "cascade" for method, _label in METHODS},
    )
