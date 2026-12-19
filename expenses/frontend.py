from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ExpenseForm, GoalForm, RecurringForm, SignUpForm
from .models import Expense, FinancialGoal, Recurring
from .forecast import forecast
from .services import ImportValidationError, import_expenses


def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('dashboard')
    return render(request, 'expenses/signup.html', {'form': form})


@login_required(login_url='login')
def dashboard(request):
    expenses = Expense.objects.filter(user=request.user)
    today = timezone.localdate()
    categories = expenses.values('category').annotate(total=Sum('amount'), count=Count('id')).order_by('-total')
    return render(request, 'expenses/dashboard.html', {
        'forecast': forecast(expenses, today),
        'expenses': Paginator(expenses.order_by('-date', '-id'), 20).get_page(request.GET.get('page')),
        'total': expenses.aggregate(total=Sum('amount'))['total'] or 0,
        'month_total': expenses.filter(date__year=today.year, date__month=today.month).aggregate(total=Sum('amount'))['total'] or 0,
        'expense_count': expenses.count(),
        'categories': categories[:5],
        'goals': FinancialGoal.objects.filter(user=request.user).order_by('deadline'),
        'recurring': Recurring.objects.filter(user=request.user).order_by('next_due'),
    })


def _edit(request, form_class, model, template_title, object_id=None):
    instance = get_object_or_404(model, pk=object_id, user=request.user) if object_id else None
    form = form_class(request.POST or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        item.user = request.user
        item.save()
        messages.success(request, 'Saved successfully.')
        return redirect('dashboard')
    return render(request, 'expenses/form.html', {'form': form, 'title': template_title})


@login_required(login_url='login')
def expense_edit(request, object_id=None):
    return _edit(request, ExpenseForm, Expense, 'Edit expense' if object_id else 'Add expense', object_id)


@login_required(login_url='login')
def goal_create(request):
    return _edit(request, GoalForm, FinancialGoal, 'Add savings goal')


@login_required(login_url='login')
def recurring_create(request):
    return _edit(request, RecurringForm, Recurring, 'Add recurring expense')


@login_required(login_url='login')
def import_csv(request):
    error = None
    if request.method == 'POST':
        uploaded = request.FILES.get('file')
        if not uploaded:
            error = 'Choose a CSV file to import.'
        else:
            try:
                count = import_expenses(uploaded, request.user)
            except ImportValidationError as exc:
                error = str(exc)
            else:
                messages.success(request, f'Imported {count} expense(s).')
                return redirect('dashboard')
    return render(request, 'expenses/import.html', {'error': error})


@login_required(login_url='login')
@require_POST
def expense_delete(request, object_id):
    get_object_or_404(Expense, pk=object_id, user=request.user).delete()
    messages.success(request, 'Expense deleted.')
    return redirect('dashboard')
