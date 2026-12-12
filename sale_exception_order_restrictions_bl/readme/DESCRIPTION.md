Odoo confirms a sales order as it was typed: with payment terms or a delivery method other
than the customer's, without the purchase order number the customer requires, with the old
prices of an expired quotation, or with 1.5 units of a product counted in units. Each of
those reaches the delivery, the invoice or the collection, and is found late. This module
turns each check into a rule of the exception engine of the Odoo community
(`sale_exception`), so the order stops before it is confirmed, and keeps confirmed orders
from being changed or cancelled once goods left or were invoiced.

The sales order is not confirmed while something sets it apart from the customer's form,
until it is fixed or a Sales administrator ignores its exceptions. Each restriction is a
rule of the sale exception engine:

- **Payment terms** other than the ones of the customer's form.
- **Delivery method**: an order with goods and no delivery method, or with another method
  than the one of its delivery address or its company. A method where the customer
  collects the goods (a pickup) is valid for any address.
- **Customer's purchase order**: a customer marked "Purchase Order Required" needs its
  number in the Customer Reference.
- **Urgent order**, with the "Urgent" tag: a Sales administrator confirms it.
- **Quantity with decimals** of goods counted in units (the unit, a dozen, a pack), like
  1.5 units: nobody ignores it, the line is fixed. Setting the precision of the
  quantities to whole numbers is not the same: it rounds without warning.
- **Expired quotation**: it is not confirmed with its old prices. "Update Prices", shown
  only on the expired quotation, brings today's prices with the same recalculation as
  changing the pricelist, today's date and a new expiration, and leaves the total before
  and after in the history.
- **Credit limit**, off: the order that takes the customer over its credit limit, as the
  quotation warns (what the customer owes, its confirmed orders to invoice and this
  order). The company that wants to stop it turns the rule on.
- **The customer's data**, off: the customer without a salesperson or without an
  industry in its form; and, in an order with goods the customer does not collect, the
  delivery address without street or city, or the form without a delivery method. Odoo
  confirms without them; the company that wants its forms complete turns on the ones it
  needs, and the order stops when it is confirmed, never while it is a draft.

Besides:

- Only a Sales administrator ignores the exceptions or unlocks a confirmed order, also
  through the API.
- The portal and automated processes are not stopped by any rule: the order is confirmed
  with the differences in its note and an activity for its salesperson.
- Confirmed orders are locked for everyone.
- An order with quantities delivered or invoiced is not cancelled, neither from the
  order nor from the list: it is undone with the return and the credit note, and then
  it is cancelled.
