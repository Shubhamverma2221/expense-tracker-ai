from rest_framework import serializers
from .models import Expense, FinancialGoal, Recurring


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = ['id', 'description', 'amount', 'category', 'date']


class FinancialGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialGoal
        fields = ['id', 'name', 'target_amount', 'current_amount', 'deadline']


class RecurringSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recurring
        fields = ['id', 'description', 'amount', 'interval', 'next_due']
