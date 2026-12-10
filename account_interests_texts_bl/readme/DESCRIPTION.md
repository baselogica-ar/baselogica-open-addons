The late payment interest of the Odoo community (`account_interests`) makes, each
period, a debit note with the interest of what each customer owes. What the customer
reads on that note is written for the module, not for the customer:

- the note at the bottom gives the rate as a decimal ("0.0218"), always names the debt
  overdue in previous periods and in the last one, even when the note charges only one
  of them, and does it without accents;
- each line is named by an internal key ("Deuda último periodo");
- the price of each line goes with all its decimals ("879,266667");
- the paper shows "Interests Invoice" as the origin of the note, and its email as its
  reference: the mark the module uses to find its notes.

This module writes the note for the customer who reads it, in the customer's language:

- **The note at the bottom**: the period and the rate as a percentage, per day, week,
  month or year as the rule repeats ("Late payment interest from 11/01/2026 to
  11/30/2026, at a rate of 2.18 % per month"); with another rate for the debt overdue
  before the period, both, each with what it charges.
- **The lines**: each one by what it charges: the debt overdue before the period, the
  invoices that fell due in it, or the payments made after their due date.
- **The price, in cents**, as the amount the line charges.
- **The paper and the email**: without the mark of the interests module as the origin
  or the reference of the note. The mark stays in the note, where the module and the
  filters of its rules use it; an invoice with an origin of its own still shows it.

Nothing else changes: the amounts, the periods, the journal, the document type, the
taxes and the validation are the ones of the interests module.
