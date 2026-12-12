# Copyright 2026 Base Lógica (baselogica.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import Command
from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase, new_test_user, tagged

SALESPERSON = "exception_rule_customer_salesperson"
INDUSTRY = "exception_rule_customer_industry"
ADDRESS = "exception_rule_delivery_address"
DELIVERY_METHOD = "exception_rule_form_delivery_method"
RULES = (SALESPERSON, INDUSTRY, ADDRESS, DELIVERY_METHOD)


@tagged("post_install", "-at_install")
class TestPartnerData(TransactionCase):
    """The rules of the customer's data come off. Turned on, each one stops the order
    whose form lacks its datum, at confirmation and never while it is a draft; the
    delivery ones, only with goods the customer does not collect. The portal confirms
    with what is missing in the note."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.salesman = new_test_user(
            cls.env, "salesman_of_the_data", groups="sales_team.group_sale_salesman"
        )
        cls.portal = new_test_user(
            cls.env, "portal_of_the_data", groups="base.group_portal"
        )
        shipping = cls.env["product.product"].create(
            {"name": "Shipping of the data", "type": "service"}
        )
        cls.zone, cls.pickup = cls.env["delivery.carrier"].create(
            [
                {
                    "name": name,
                    "delivery_type": "fixed",
                    "fixed_price": 0.0,
                    "product_id": shipping.id,
                    "bl_customer_collects": collects,
                }
                for name, collects in (("North Zone", False), ("Counter", True))
            ]
        )
        cls.industry = cls.env["res.partner.industry"].create({"name": "Hardware"})
        cls.goods = cls.env["product.product"].create(
            {"name": "Paint", "type": "consu", "list_price": 30.0}
        )
        cls.service = cls.env["product.product"].create(
            {"name": "Painting", "type": "service", "list_price": 80.0}
        )
        cls.rules = cls.env["exception.rule"].union(
            cls.env.ref(f"sale_exception_order_restrictions_bl.{xmlid}")
            for xmlid in RULES
        )

    def _rule(self, xmlid):
        return self.env.ref(f"sale_exception_order_restrictions_bl.{xmlid}")

    def _customer(self, **values):
        """A customer with its form complete, but for what `values` changes."""
        return self.env["res.partner"].create(
            {
                "name": "Hardware store of the data",
                "is_company": True,
                "user_id": self.salesman.id,
                "industry_id": self.industry.id,
                "street": "Main Street 123",
                "city": "Rosario",
                "property_delivery_carrier_id": self.zone.id,
                **values,
            }
        )

    def _order(self, customer, product=None, carrier=None):
        """The quotation through the form, as the salesperson enters it, with the
        delivery method of the form (or `carrier`) when it carries goods."""
        form = Form(self.env["sale.order"].with_user(self.salesman))
        form.partner_id = customer
        with form.order_line.new() as line:
            line.product_id = product or self.goods
        order = form.save()
        if order._bl_has_goods():
            order.sudo().set_delivery_line(carrier or self.zone, 0.0)
        return order

    def _exceptions(self, order):
        """The rules of the customer's data that stop the order, as the engine
        measures them at confirmation, without storing them."""
        self.env.invalidate_all()
        rule_ids = order.with_user(self.salesman)._get_exceptions()[0]
        return self.env["exception.rule"].browse(rule_ids) & self.rules

    def test_the_rules_come_off_and_do_not_stop(self):
        """The four rules by method, on the sales order, off and not blocking: a
        customer without any of the data is confirmed as in Odoo."""
        for rule in self.rules:
            self.assertEqual(
                (rule.model, rule.exception_type, rule.active, rule.is_blocking),
                ("sale.order", "by_method", False, False),
            )
        customer = self._customer(
            user_id=False,
            industry_id=False,
            street=False,
            city=False,
            property_delivery_carrier_id=False,
        )
        order = self._order(customer)
        self.assertFalse(self._exceptions(order))
        order.with_user(self.salesman).action_confirm()
        self.assertEqual(order.state, "sale")

    def test_each_missing_datum_stops_through_its_rule(self):
        """Turned on, each missing datum stops the order through its rule, and only
        through it; the complete form, through none."""
        self.rules.active = True
        cases = (
            ("complete", {}, []),
            ("without salesperson", {"user_id": False}, [SALESPERSON]),
            ("without industry", {"industry_id": False}, [INDUSTRY]),
            ("without street", {"street": False}, [ADDRESS]),
            ("with a blank city", {"city": "  "}, [ADDRESS]),
            (
                "without delivery method",
                {"property_delivery_carrier_id": False},
                [DELIVERY_METHOD],
            ),
        )
        for case, values, expected in cases:
            with self.subTest(case):
                order = self._order(self._customer(**values))
                self.assertEqual(
                    self._exceptions(order),
                    self.env["exception.rule"].union(
                        self._rule(xmlid) for xmlid in expected
                    ),
                )

    def test_the_company_form_counts_for_its_contacts(self):
        """The salesperson and the delivery method of the company count for a
        contact that has none, as Odoo proposes them in the order; the industry is
        the company's."""
        self.rules.active = True
        company = self._customer()
        contact = self.env["res.partner"].create(
            {
                "name": "Buyer of the hardware store",
                "parent_id": company.id,
                "street": "Side Street 45",
                "city": "Rosario",
            }
        )
        # Odoo gives a new contact the salesperson of its company: the one created
        # before the company had one keeps it empty
        contact.user_id = False
        self.assertFalse(
            contact.with_company(self.env.company).property_delivery_carrier_id
        )
        self.assertFalse(self._exceptions(self._order(contact)))
        company.user_id = False
        self.assertEqual(
            self._exceptions(self._order(contact)), self._rule(SALESPERSON)
        )

    def test_services_and_pickups_need_no_delivery_data(self):
        """An order of services, or of goods the customer collects, needs neither the
        street and the city nor the delivery method of the form."""
        self.rules.active = True
        customer = self._customer(
            street=False, city=False, property_delivery_carrier_id=False
        )
        self.assertFalse(self._exceptions(self._order(customer, self.service)))
        self.assertFalse(self._exceptions(self._order(customer, carrier=self.pickup)))
        self.assertEqual(
            self._exceptions(self._order(customer)),
            self._rule(ADDRESS) | self._rule(DELIVERY_METHOD),
        )

    def test_a_draft_is_not_stopped_but_its_confirmation_is(self):
        """A draft without the data (an order taken from a chat, an import) is
        created and changed; it is stopped when confirmed, and it is confirmed once
        the form is complete."""
        self.rules.active = True
        customer = self._customer(user_id=False)
        order = self._order(customer)
        order.order_line = [Command.create({"product_id": self.goods.id})]
        self.assertEqual(order.state, "draft")
        self.assertFalse(order.exception_ids)
        with self.assertRaises(UserError):
            order.with_user(self.salesman).action_confirm()
        self.assertEqual(order.state, "draft")
        customer.user_id = self.salesman
        order.with_user(self.salesman).action_confirm()
        self.assertEqual(order.state, "sale")

    def test_the_portal_confirms_with_what_is_missing_in_the_note(self):
        """The customer from the portal is not stopped: the order is confirmed with
        each missing datum in the note and an activity for its salesperson."""
        self.rules.active = True
        order = self._order(self._customer(user_id=False, industry_id=False))
        order.with_user(self.portal).sudo()._validate_order()
        self.assertEqual(order.state, "sale")
        note = order.message_ids.filtered(
            lambda m: "Confirmed with differences" in (m.body or "")
        )
        self.assertIn("no salesperson in the form of", note.body)
        self.assertIn("no industry in the form of", note.body)
        self.assertEqual(order.activity_ids.user_id, self.salesman)
