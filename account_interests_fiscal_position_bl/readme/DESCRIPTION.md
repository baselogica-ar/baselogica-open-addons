The late payment interest of the Odoo community (`account_interests`) makes, each
period, a debit note with the interest of what each customer owes. This module makes
that note carry the VAT of the invoices it charges and speak to the customer who reads
it.

**The VAT of the invoices it charges.** The note takes its fiscal position, and with it
its VAT, from the customer's form. When the form no longer says how the overdue invoices
were made, the note goes out with another VAT: a customer that buys now without VAT and
still owes an invoice made with VAT gets a note without VAT, and the other way round.
The interest is part of the price of the sale paid late, so it carries the VAT of that
sale:

- **The fiscal position of the overdue invoices**: the note takes the one of the
  invoices whose interest it charges (the ones still overdue and, with late payment
  interest, the ones paid late in the period), not the one of the customer's form.
- **Several fiscal positions**: when the overdue invoices of a customer in the same
  company have different ones, which normal work does not make, the note takes the one
  of the largest part of the debt.
- **The taxes, as on an invoice**: the taxes of the interest product, mapped by that
  fiscal position. A branch without taxes of its own uses the ones of its parent
  company, as Odoo does on its invoices: without this module, the note of a branch goes
  out without taxes.

**The customer's words.** What the customer reads on the note is written for the
interests module: the note at the bottom gives the rate as a decimal ("0.0218"), always
names the debt overdue in previous periods and in the last one, even when the note
charges only one of them, and does it without accents; each line is named by an
internal key ("Deuda último periodo"); the price of each line goes with all its
decimals ("879,266667"); and the paper shows "Interests Invoice" as the origin of the
note, and its email as its reference: the mark the module uses to find its notes. This
module writes the note for the customer, in the customer's language:

- **The note at the bottom**: the period and the rate as a percentage, per day, week,
  month or year as the rule repeats ("Late payment interest from 11/01/2026 to
  11/30/2026, at a rate of 2.18 % per month"); with another rate for the debt overdue
  before the period, both, each with what it charges.
- **The lines**: each one by what it charges: the debt overdue before the period, the
  invoices that fell due in it, or the payments made after their due date.
- **The price, in cents**, as the amount the line charges.
- **The invoiced period**: the one whose interest the note charges, and not the month of
  the date of the note, on its paper and on the electronic invoice.
- **The paper and the email**: without the mark of the interests module as the origin
  or the reference of the note. The mark stays in the note, where the module and the
  filters of its rules use it; an invoice with an origin of its own still shows it.

Nothing else changes: the amounts, the periods, the journal, the document type and the
validation stay as the interests module makes them.
