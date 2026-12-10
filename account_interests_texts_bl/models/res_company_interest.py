# Copyright 2026 Base Lógica (baselogica.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from dateutil.relativedelta import relativedelta

from odoo import models
from odoo.tools.misc import format_date, formatLang

# The keys the interests module gives to what a note charges, which it also writes as
# the name of each line (account_interests, models/res_company_interest.py): the debt
# overdue before the period, the invoices that fell due in it and, with late payment
# interest, the payments made after their due date.
BEFORE = "Deuda periodos anteriores"
IN_THE_PERIOD = "Deuda último periodo"
PAID_LATE = "Deuda pagos vencidos"


class ResCompanyInterest(models.Model):
    _inherit = "res.company.interest"

    def _prepare_interest_invoice(self, partner, debt, to_date, journal):
        vals = super()._prepare_interest_invoice(partner, debt, to_date, journal)
        if not vals:
            return vals
        # in the language of the customer who reads the note, not of the user who runs
        # the scheduled action
        rule = self.with_context(lang=partner.lang or self.env.user.lang)
        names = rule._bl_line_names()
        currency = self.company_id.currency_id
        for command in vals["invoice_line_ids"]:
            line = command[2]
            line["name"] = names.get(line["name"], line["name"])
            # in cents, as the amount the line charges
            line["price_unit"] = currency.round(line["price_unit"])
        vals["narration"] = rule._bl_note_text(debt, to_date)
        return vals

    def _bl_line_names(self):
        """Each line of the note, by what it charges."""
        return {
            BEFORE: self.env._("Interest on the debt overdue before the period"),
            IN_THE_PERIOD: self.env._(
                "Interest on the invoices that fell due in the period"
            ),
            PAID_LATE: self.env._("Interest on the payments made after their due date"),
        }

    def _bl_note_text(self, debt, to_date):
        """The note at the bottom: the period and the rate of what the note charges, as
        a percentage. The debt overdue before the period takes its own rate, when the
        rule has one; the rest, the rate of the rule, as the interests module computes
        them."""
        self.ensure_one()
        start = to_date + self._calculate_date_deltas(self.rule_type, -self.interval)
        end = to_date - relativedelta(days=1)
        per = {
            "daily": self.env._("per day"),
            "weekly": self.env._("per week"),
            "monthly": self.env._("per month"),
            "yearly": self.env._("per year"),
        }[self.rule_type]
        charged = [
            key
            for key, value in debt.items()
            if isinstance(value, int | float) and value > 0
        ]
        before = self.past_due_rate or self.rate
        rates = {before if key == BEFORE else self.rate for key in charged}
        period = {
            "start": format_date(self.env, start),
            "end": format_date(self.env, end),
            "per": per,
        }
        if len(rates) > 1:
            return self.env._(
                "Late payment interest from %(start)s to %(end)s: %(before)s %(per)s "
                "on the debt overdue before the period and %(rate)s %(per)s on the "
                "rest.",
                before=self._bl_percent(before),
                rate=self._bl_percent(self.rate),
                **period,
            )
        return self.env._(
            "Late payment interest from %(start)s to %(end)s, at a rate of %(rate)s "
            "%(per)s.",
            rate=self._bl_percent(rates.pop() if rates else self.rate),
            **period,
        )

    def _bl_percent(self, rate):
        """A rate of the rule, a fraction of four decimals (0.0218), as the customer
        reads it (2,18 %)."""
        return f"{formatLang(self.env, rate * 100, digits=2)} %"
