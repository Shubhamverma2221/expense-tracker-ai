from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ExpenseViewSet, FinancialGoalViewSet, RecurringViewSet, import_csv, summary

router = DefaultRouter()
router.register('expenses', ExpenseViewSet)
router.register('goals', FinancialGoalViewSet)
router.register('recurring', RecurringViewSet)

urlpatterns = [path('summary/', summary), path('import/', import_csv), path('', include(router.urls))]
