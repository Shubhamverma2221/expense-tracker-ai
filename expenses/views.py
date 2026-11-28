from datetime import date
from decimal import Decimal

from django.db.models import Sum
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from .models import Expense, FinancialGoal, Recurring
from .serializers import ExpenseSerializer, FinancialGoalSerializer, RecurringSerializer
from .services import import_expenses, ImportValidationError


class OwnedModelViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExpenseViewSet(OwnedModelViewSet):
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer


class FinancialGoalViewSet(OwnedModelViewSet):
    queryset = FinancialGoal.objects.all()
    serializer_class = FinancialGoalSerializer


class RecurringViewSet(OwnedModelViewSet):
    queryset = Recurring.objects.all()
    serializer_class = RecurringSerializer


@api_view(['GET'])
def summary(request):
    """Aggregate the authenticated user's expenses by category and month."""
    queryset = Expense.objects.filter(user=request.user)
    start = request.query_params.get('start')
    end = request.query_params.get('end')
    try:
        if start:
            queryset = queryset.filter(date__gte=date.fromisoformat(start))
        if end:
            queryset = queryset.filter(date__lte=date.fromisoformat(end))
        if start and end and date.fromisoformat(start) > date.fromisoformat(end):
            raise ValueError('start is after end')
    except ValueError:
        return Response({'detail': 'Use valid ISO dates (YYYY-MM-DD), with start no later than end.'}, status=400)
    from django.db.models.functions import TruncMonth
    return Response({
        'count': queryset.count(),
        'total': str(queryset.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')),
        'by_category': [{'category': row['category'] or 'Uncategorized', 'total': str(row['total'])}
                        for row in queryset.values('category').annotate(total=Sum('amount')).order_by('category')],
        'by_month': [{'month': row['month'].strftime('%Y-%m'), 'total': str(row['total'])}
                     for row in queryset.annotate(month=TruncMonth('date')).values('month').annotate(total=Sum('amount')).order_by('month')],
    })


@api_view(['POST'])
@parser_classes([MultiPartParser])
def import_csv(request):
    uploaded = request.FILES.get('file')
    if not uploaded:
        return Response({'detail': 'Upload a CSV file in the file field.'}, status=400)
    try:
        count = import_expenses(uploaded, request.user)
    except ImportValidationError as exc:
        return Response({'detail': str(exc)}, status=400)
    return Response({'imported': count}, status=status.HTTP_201_CREATED)
