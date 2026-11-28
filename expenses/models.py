from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Expense(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='expenses')
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    category = models.CharField(max_length=100, blank=True)
    date = models.DateField()

    class Meta:
        ordering = ['-date', '-id']
        indexes = [models.Index(fields=['user', 'date'], name='expense_user_date_idx')]

    def __str__(self):
        return f'{self.date} - {self.description} - {self.amount}'


class FinancialGoal(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='goals')
    name = models.CharField(max_length=100)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    deadline = models.DateField()

    def __str__(self):
        return f'{self.name} ({self.current_amount}/{self.target_amount})'


class Recurring(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recurrings')
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    interval = models.CharField(max_length=50)
    next_due = models.DateField()

    def __str__(self):
        return f'{self.description} - {self.amount} ({self.interval})'
