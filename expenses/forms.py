from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Expense, FinancialGoal, Recurring


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username',)


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ('description', 'amount', 'category', 'date')
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError('Enter an amount greater than zero.')
        return amount


class GoalForm(forms.ModelForm):
    class Meta:
        model = FinancialGoal
        fields = ('name', 'target_amount', 'current_amount', 'deadline')
        widgets = {'deadline': forms.DateInput(attrs={'type': 'date'})}

    def clean_target_amount(self):
        amount = self.cleaned_data['target_amount']
        if amount <= 0:
            raise forms.ValidationError('Enter a target greater than zero.')
        return amount

    def clean_current_amount(self):
        amount = self.cleaned_data['current_amount']
        if amount < 0:
            raise forms.ValidationError('Enter zero or a positive amount.')
        return amount


class RecurringForm(forms.ModelForm):
    class Meta:
        model = Recurring
        fields = ('description', 'amount', 'interval', 'next_due')
        widgets = {'next_due': forms.DateInput(attrs={'type': 'date'})}

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError('Enter an amount greater than zero.')
        return amount
