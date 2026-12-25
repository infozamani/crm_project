"""تست‌های کنترل دسترسی و قواعد کسب‌وکار."""
from datetime import date

from django.test import TestCase
from django.urls import reverse

from apps.customers.models import Customer, SalesOpportunity
from apps.inventory.models import InventoryTransaction, Part, PartRequest
from apps.sales.models import Contract, Quote
from apps.users.models import Role, User
from apps.users.management.commands.setup_groups import Command
from apps.workshop.models import ServiceRequest, TaskAssignment, Technician


class SecurityTests(TestCase):
    def setUp(self):
        self.users = {r: User.objects.create_user(username=r, password='x', role=r) for r in Role.values}
        Command().handle()
        self.customer = Customer.objects.create(name='</script><b>x', national_or_economic_id='1234567890',
                                                phone_number='1')
        self.customer.portal_user = self.users[Role.CUSTOMER]
        self.customer.save()
        self.opp = SalesOpportunity.objects.create(
            customer=self.customer, title='t', machine_model='m', estimated_budget=1,
            owner=self.users[Role.SALES_MANAGER])
        self.contract = Contract.objects.create(
            customer=self.customer, contract_type='cash', signed_date=date.today(), total_amount=100)
        self.tech = Technician.objects.create(user=self.users[Role.TECHNICIAN], specialty='s')
        self.sr = ServiceRequest.objects.create(customer=self.customer, machine_identifier='A', fault_type='f')

    def as_role(self, role):
        self.client.force_login(self.users[role])
        return self.client

    def test_anonymous_cannot_download_inventory_report(self):
        self.assertEqual(self.client.get(reverse('inventory:turnover_report_csv')).status_code, 302)

    def test_technician_cannot_see_or_delete_financial_data(self):
        c = self.as_role(Role.TECHNICIAN)
        for url in [reverse('reports:sales_report_csv'), reverse('sales:contract_list'),
                    reverse('customers:customer_list')]:
            self.assertEqual(c.get(url).status_code, 403, url)
        self.assertEqual(c.post(reverse('sales:contract_delete', args=[self.contract.pk])).status_code, 403)
        self.assertEqual(c.post(reverse('workshop:technician_create'), {}).status_code, 403)

    def test_technician_sees_only_assigned_requests(self):
        url = reverse('workshop:service_request_detail', args=[self.sr.pk])
        c = self.as_role(Role.TECHNICIAN)
        self.assertEqual(c.get(url).status_code, 404)
        TaskAssignment.objects.create(service_request=self.sr, technician=self.tech, start_date=date.today())
        self.assertEqual(c.get(url).status_code, 200)

    def test_sales_rep_cannot_open_others_opportunity(self):
        url = reverse('customers:opportunity_detail', args=[self.opp.pk])
        self.assertEqual(self.as_role(Role.SALES_REP).get(url).status_code, 404)

    def test_no_stock_means_no_fulfill(self):
        part = Part.objects.create(name='p', code='c', unit_price=1)
        request = PartRequest.objects.create(part=part, quantity_requested=5)
        self.as_role(Role.STOREKEEPER).post(reverse('inventory:part_request_fulfill', args=[request.pk]))
        self.assertFalse(InventoryTransaction.objects.exists())

    def test_draft_quote_hidden_and_expired_not_approvable(self):
        quote = Quote.objects.create(opportunity=self.opp, valid_until=date(2020, 1, 1))
        c = self.as_role(Role.CUSTOMER)
        self.assertEqual(c.get(reverse('portal:quote_detail', args=[quote.pk])).status_code, 404)
        Quote.objects.filter(pk=quote.pk).update(status=Quote.Status.SENT)
        c.post(reverse('portal:quote_respond', args=[quote.pk]), {'decision': 'approve'})
        quote.refresh_from_db()
        self.assertEqual(quote.status, Quote.Status.SENT)

    def test_role_change_moves_group(self):
        user = self.users[Role.SALES_REP]
        user.role = Role.ACCOUNTANT
        user.save()
        self.assertEqual([g.name for g in user.groups.all()], [Role.ACCOUNTANT.label])

    def test_no_page_crashes_for_any_role(self):
        from django.urls import URLPattern, get_resolver
        quote = Quote.objects.create(opportunity=self.opp, valid_until=date.today())
        part = Part.objects.create(name='p', code='c', unit_price=1)
        pks = {'customers': self.customer.pk, 'opportunity': self.opp.pk, 'quote': quote.pk,
               'contract': self.contract.pk, 'service_request': self.sr.pk, 'part': part.pk}
        for ns in ['reports', 'users', 'customers', 'sales', 'workshop', 'inventory', 'portal',
                   'notifications', 'chat']:
            _, resolver = get_resolver().namespace_dict[ns]
            for p in resolver.url_patterns:
                if not isinstance(p, URLPattern) or p.name in ('logout',):
                    continue
                kwargs = {}
                for name in p.pattern.converters:
                    key = next((k for k in pks if p.name.startswith(k.rstrip('s'))), 'customers')
                    kwargs[name] = pks.get(name.replace('_pk', ''), pks[key])
                url = reverse(f'{ns}:{p.name}', kwargs=kwargs)
                for role in Role.values:
                    with self.subTest(url=url, role=role):
                        self.assertLess(self.as_role(role).get(url).status_code, 500)
