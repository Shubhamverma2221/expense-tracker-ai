from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Expense, FinancialGoal, Recurring


class ExpenseAPITests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.alice = User.objects.create_user('alice', password='strong-password-123')
        self.bob = User.objects.create_user('bob', password='strong-password-123')
        self.client = APIClient()
        self.mine = Expense.objects.create(user=self.alice, description='Lunch', amount='12.50', category='Food', date='2026-01-02')
        self.other = Expense.objects.create(user=self.bob, description='Private', amount='99.00', category='Other', date='2026-01-03')

    def test_requires_authentication(self):
        self.assertIn(self.client.get('/api/expenses/').status_code, (401, 403))
        self.assertIn(self.client.get('/api/summary/').status_code, (401, 403))

    def test_isolates_users_and_ignores_submitted_owner(self):
        self.client.force_authenticate(self.alice)
        response = self.client.get('/api/expenses/')
        self.assertEqual([item['id'] for item in response.data], [self.mine.id])
        self.assertEqual(self.client.get(f'/api/expenses/{self.other.id}/').status_code, 404)
        self.assertEqual(self.client.delete(f'/api/expenses/{self.other.id}/').status_code, 404)
        response = self.client.post('/api/expenses/', {'user': self.bob.id, 'description': 'Tea', 'amount': '10.00', 'category': 'Food', 'date': '2026-01-04'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Expense.objects.get(pk=response.data['id']).user, self.alice)

    def test_goals_and_recurring_are_user_scoped(self):
        goal = FinancialGoal.objects.create(user=self.bob, name='Goal', target_amount='10', deadline='2026-02-01')
        recurring = Recurring.objects.create(user=self.bob, description='Rent', amount='10', interval='monthly', next_due='2026-02-01')
        self.client.force_authenticate(self.alice)
        self.assertEqual(self.client.get(f'/api/goals/{goal.pk}/').status_code, 404)
        self.assertEqual(self.client.get(f'/api/recurring/{recurring.pk}/').status_code, 404)

    def test_summary_filters_and_aggregates_own_records(self):
        Expense.objects.create(user=self.alice, description='Bus', amount='2.50', category='Travel', date='2026-02-02')
        self.client.force_authenticate(self.alice)
        response = self.client.get('/api/summary/', {'start': '2026-01-01', 'end': '2026-01-31'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(Decimal(response.data['total']), Decimal('12.50'))
        self.assertEqual(response.data['by_category'][0]['category'], 'Food')
        self.assertEqual(self.client.get('/api/summary/', {'start': 'bad'}).status_code, 400)

    def test_csv_import_validates_all_rows_before_saving(self):
        self.client.force_authenticate(self.alice)
        bad = SimpleUploadedFile('bad.csv', b'date,description,amount,category\n2026-01-05,Tea,2.00,Food\n2026-01-06,Bad,-1.00,Food\n', content_type='text/csv')
        response = self.client.post('/api/import/', {'file': bad}, format='multipart')
        self.assertEqual(response.status_code, 400)
        self.assertIn('Row 3', response.data['detail'])
        self.assertEqual(Expense.objects.filter(user=self.alice).count(), 1)
        good = SimpleUploadedFile('good.csv', b'date,description,amount,category\n2026-01-05,Tea,2.00,Food\n2026-01-06,Bus,3.00,Travel\n', content_type='text/csv')
        response = self.client.post('/api/import/', {'file': good}, format='multipart')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['imported'], 2)
        self.assertEqual(Expense.objects.filter(user=self.alice).count(), 3)


class FrontendTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.alice = User.objects.create_user('alice', password='strong-password-123')
        self.bob = User.objects.create_user('bob', password='strong-password-123')
        self.other = Expense.objects.create(user=self.bob, description='Private', amount='99', category='Other', date='2026-01-03')

    def test_dashboard_and_edits_are_private(self):
        self.assertEqual(self.client.get('/').status_code, 302)
        self.client.force_login(self.alice)
        self.assertNotContains(self.client.get('/'), 'Private')
        self.assertEqual(self.client.get(f'/expenses/{self.other.pk}/edit/').status_code, 404)
        self.assertEqual(self.client.post(f'/expenses/{self.other.pk}/delete/').status_code, 404)
        self.assertTrue(Expense.objects.filter(pk=self.other.pk).exists())

    def test_add_expense_and_import_for_logged_in_user(self):
        self.client.force_login(self.alice)
        response = self.client.post('/expenses/new/', {'description': 'Tea', 'amount': '2.00', 'category': 'Food', 'date': '2026-01-05'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Expense.objects.get(description='Tea').user, self.alice)
        bad = SimpleUploadedFile('bad.csv', b'date,description,amount,category\n2026-01-06,Bus,3,Travel\n2026-01-07,Invalid,-2,Other\n', content_type='text/csv')
        response = self.client.post('/expenses/import/', {'file': bad})
        self.assertContains(response, 'Row 3')
        self.assertFalse(Expense.objects.filter(description='Bus').exists())

    def test_older_expenses_are_accessible_and_pagination_is_user_scoped(self):
        Expense.objects.create(user=self.alice, description='Oldest entry', amount='1', category='Food', date='2020-01-01')
        for index in range(20):
            Expense.objects.create(user=self.alice, description=f'New entry {index}', amount='1', category='Food', date='2026-01-01')
        self.client.force_login(self.alice)
        first = self.client.get('/')
        self.assertNotContains(first, 'Oldest entry')
        self.assertContains(first, '?page=2')
        second = self.client.get('/', {'page': 2})
        self.assertContains(second, 'Oldest entry')
        self.assertNotContains(second, 'Private')
        old_expense = Expense.objects.get(description='Oldest entry')
        self.assertContains(second, f'/expenses/{old_expense.pk}/edit/')
        self.assertEqual(self.client.get(f'/expenses/{old_expense.pk}/edit/').status_code, 200)
