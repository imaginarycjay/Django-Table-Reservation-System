from django.test import TestCase, Client
from django.urls import reverse
from django.core.exceptions import ValidationError
from datetime import date, time
from decimal import Decimal
import json

from .models import (
    Customer,
    TableCategory,
    Table,
    ReservationStatus,
    Reservation,
    Payment,
    AuditLog,
)
from .forms import ReservationForm, CustomerForm, TableForm, PaymentForm


class ModelAndFormTests(TestCase):
    def setUp(self):
        self.category = TableCategory.objects.create(
            name="Outdoor Patio",
            description="Nice outdoor view"
        )
        self.table = Table.objects.create(
            category=self.category,
            table_number="T-01",
            capacity=4,
            location="Patio Section",
            is_active=True
        )
        self.customer = Customer.objects.create(
            first_name="Jane",
            last_name="Doe",
            email="jane.doe@example.com",
            phone="1234567890"
        )
        self.status_pending = ReservationStatus.objects.create(
            name="PENDING",
            description="Pending confirmation"
        )
        self.status_cancelled = ReservationStatus.objects.create(
            name="CANCELLED",
            description="Cancelled reservation"
        )

    def test_customer_str(self):
        self.assertEqual(str(self.customer), "Jane Doe")

    def test_table_category_str(self):
        self.assertEqual(str(self.category), "Outdoor Patio")

    def test_table_str(self):
        self.assertEqual(str(self.table), "Table T-01 (Capacity: 4)")

    def test_reservation_creation_and_audit(self):
        reservation = Reservation.objects.create(
            customer=self.customer,
            table=self.table,
            reservation_date=date.today(),
            start_time=time(18, 0),
            end_time=time(20, 0),
            guests=2,
            status=self.status_pending,
            notes="Birthday celebration"
        )
        self.assertIn("Jane Doe", str(reservation))

        # Test Payment creation
        payment = Payment.objects.create(
            reservation=reservation,
            amount=Decimal("50.00"),
            payment_method="Credit Card",
            payment_status="PAID"
        )
        self.assertEqual(payment.payment_status, "PAID")
        self.assertEqual(str(payment.amount), "50.00")

    def test_reservation_form_validation_invalid_guests(self):
        form_data = {
            'customer': self.customer.id,
            'table': self.table.id,
            'reservation_date': date.today(),
            'start_time': '18:00',
            'end_time': '19:00',
            'guests': 0,
            'status': self.status_pending.id,
        }
        form = ReservationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('guests', form.errors)

    def test_reservation_form_validation_invalid_time(self):
        form_data = {
            'customer': self.customer.id,
            'table': self.table.id,
            'reservation_date': date.today(),
            'start_time': '20:00',
            'end_time': '18:00',
            'guests': 2,
            'status': self.status_pending.id,
        }
        form = ReservationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('end_time', form.errors)

    def test_reservation_form_validation_exceed_capacity(self):
        form_data = {
            'customer': self.customer.id,
            'table': self.table.id,
            'reservation_date': date.today(),
            'start_time': '18:00',
            'end_time': '20:00',
            'guests': 10,  # Capacity is 4
            'status': self.status_pending.id,
        }
        form = ReservationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('guests', form.errors)


class ViewsAndUrlsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = TableCategory.objects.create(name="VIP", description="VIP tables")
        self.table = Table.objects.create(
            category=self.category,
            table_number="V-1",
            capacity=6,
            location="2nd floor",
            is_active=True
        )
        self.customer = Customer.objects.create(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
            phone="9876543210"
        )
        self.status_pending = ReservationStatus.objects.create(name="PENDING")
        self.status_cancelled = ReservationStatus.objects.create(name="CANCELLED")

    def test_customer_views(self):
        # Create
        res = self.client.post(
            reverse('reservation_app:customer-create'),
            data=json.dumps({
                'first_name': 'Bob',
                'last_name': 'Johnson',
                'email': 'bob@example.com',
                'phone': '5551234567'
            }),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 201)
        bob_id = res.json()['customer']['id']

        # List
        res = self.client.get(reverse('reservation_app:customer-list'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()['customers']), 2)

        # Detail
        res = self.client.get(reverse('reservation_app:customer-detail', kwargs={'pk': bob_id}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['first_name'], 'Bob')

        # Update
        res = self.client.post(
            reverse('reservation_app:customer-update', kwargs={'pk': bob_id}),
            data=json.dumps({
                'first_name': 'Robert',
                'last_name': 'Johnson',
                'email': 'bob@example.com',
                'phone': '5551234567'
            }),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['customer']['first_name'], 'Robert')

        # Delete
        res = self.client.post(reverse('reservation_app:customer-delete', kwargs={'pk': bob_id}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Customer.objects.filter(pk=bob_id).count(), 0)

    def test_reservation_workflow_and_audit(self):
        # Create reservation via view
        res = self.client.post(
            reverse('reservation_app:reservation-create'),
            data=json.dumps({
                'customer': self.customer.id,
                'table': self.table.id,
                'reservation_date': '2026-08-20',
                'start_time': '19:00',
                'end_time': '21:00',
                'guests': 4,
                'status': self.status_pending.id,
                'notes': 'Anniversary'
            }),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 201)
        res_id = res.json()['reservation']['id']

        # Verify audit log was created
        audit_logs = AuditLog.objects.filter(reservation_id=res_id)
        self.assertEqual(audit_logs.count(), 1)
        self.assertEqual(audit_logs.first().action, 'RESERVATION_CREATED')

        # Filter reservations by customer and date
        res = self.client.get(f"{reverse('reservation_app:reservation-list')}?customer={self.customer.id}")
        self.assertEqual(len(res.json()['reservations']), 1)

        res = self.client.get(f"{reverse('reservation_app:reservation-list')}?date=2026-08-20")
        self.assertEqual(len(res.json()['reservations']), 1)

        res = self.client.get(f"{reverse('reservation_app:reservation-list')}?date=2026-08-21")
        self.assertEqual(len(res.json()['reservations']), 0)

        # Cancel reservation
        res = self.client.post(reverse('reservation_app:reservation-cancel', kwargs={'pk': res_id}))
        self.assertEqual(res.status_code, 200)

        # Verify audit log updated
        self.assertEqual(AuditLog.objects.filter(reservation_id=res_id).count(), 2)

        # Filter audit logs view
        res = self.client.get(f"{reverse('reservation_app:audit-log-list')}?reservation={res_id}")
        self.assertEqual(len(res.json()['audit_logs']), 2)
