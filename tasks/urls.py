from django.urls import path
from .views import (
    UserListCreateView, UserDetailView,
    TaskListView, TaskCreateView, TaskUpdateView, TaskReportView, dashboard, task_reports_page,  custom_login, custom_logout,
user_create_page, user_delete
)

urlpatterns = [
    # User Management (Only SuperAdmin)
    path("users/", UserListCreateView.as_view(), name="user-list"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),

    # Task Management
    path("tasks/", TaskListView.as_view(), name="task-list"),
    path("tasks/create/", TaskCreateView.as_view(), name="task-create"),
    path("tasks/<int:pk>/update/", TaskUpdateView.as_view(), name="task-update"),

    # Reports
    path("reports/", TaskReportView.as_view(), name="task-report"),

  # Admin panel pages
    path("login/", custom_login, name="login"),
    path("logout/", custom_logout, name="custom_logout"),
    path('admin-panel/', dashboard, name='dashboard'),
    path('admin-panel/users/create/', user_create_page, name='user_create_page'),
    path('admin-panel/users/<int:pk>/delete/', user_delete, name='user_delete'),
    path('admin-panel/reports/', task_reports_page, name='task_reports_page'),

]




