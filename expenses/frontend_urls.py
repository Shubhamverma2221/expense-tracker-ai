from django.contrib.auth import views as auth_views
from django.urls import path

from . import frontend

urlpatterns = [
    path('', frontend.dashboard, name='dashboard'),
    path('signup/', frontend.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='expenses/login.html', redirect_authenticated_user=True, next_page='dashboard'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('expenses/new/', frontend.expense_edit, name='expense_create'),
    path('expenses/import/', frontend.import_csv, name='import_csv'),
    path('expenses/<int:object_id>/edit/', frontend.expense_edit, name='expense_edit'),
    path('expenses/<int:object_id>/delete/', frontend.expense_delete, name='expense_delete'),
    path('goals/new/', frontend.goal_create, name='goal_create'),
    path('recurring/new/', frontend.recurring_create, name='recurring_create'),
]
