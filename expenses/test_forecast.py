from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from .models import Expense
from .forecast import forecast


class ForecastTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.user = get_user_model().objects.create_user('owner')
        self.client.force_login(self.user)

    def add(self, days, amount, owner=None):
        Expense.objects.create(user=owner or self.user, date=self.today-timedelta(days=days),
                               description='Food', amount=amount)

    def test_private_and_past_only(self):
        for day in (1, 8, 15):
            self.add(day, 100)
        self.add(-1, 999)
        self.add(0, 999)
        self.add(57, 999)
        self.add(1, 999, get_user_model().objects.create_user('other'))
        response = self.client.get('/')
        self.assertContains(response, 'AI forecast')
        self.assertEqual(response.context['forecast']['estimate'], 100)

    def test_sparse_history(self):
        self.add(56, 20)
        self.add(1, 30)
        self.assertNotIn('estimate', forecast(self.user.expenses.all(), self.today))

    def test_trend_and_floor(self):
        for day, amount in [(1, 30), (8, 20), (15, 10)]:
            self.add(day, amount)
        self.assertGreater(forecast(self.user.expenses.all(), self.today)['estimate'], 20)
        self.add(56, 10000)
        self.assertEqual(forecast(self.user.expenses.all(), self.today)['estimate'], 0)
