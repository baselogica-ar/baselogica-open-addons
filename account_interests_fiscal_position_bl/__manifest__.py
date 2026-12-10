# Copyright 2026 Base Lógica (baselogica.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Interest Notes: the Fiscal Position of the Overdue Invoice and the "
    "Customer's Words",
    "summary": "The late payment interest note carries the VAT of the overdue invoices "
    "it charges, not the one of the customer's form, and says what it charges in the "
    "customer's words: the period, the rate as a percentage and each line by what it "
    "charges, in cents, without the mark of the interests module on its paper and its "
    "email.",
    "version": "20.0.1.1.1",
    "category": "Accounting/Accounting",
    "author": "Base Lógica",
    "website": "https://github.com/baselogica-ar/baselogica-open-addons",
    "license": "AGPL-3",
    "development_status": "Beta",
    "depends": ["account_interests", "l10n_ar"],
    "data": ["views/report_invoice.xml"],
    # wherever the interests module is, in an Argentine company, its note follows the
    # overdue invoices and reads well
    "auto_install": True,
}
