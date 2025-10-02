from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import render
from rest_framework.permissions import IsAuthenticated
from .models import Task, User
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect, get_object_or_404
from .forms import UserForm
from .models import User, Task
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .serializers import TaskSerializer, UserSerializer
from .permissions import (
    IsAdmin, IsSuperAdmin, IsUser,
    IsAdminOrSuperAdmin, IsOwnerOrReadOnly
)


def custom_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")
        else:
            return render(request, "login.html", {"error": "Invalid credentials"})
    return render(request, "admin_panel/login.html")

def custom_logout(request):
    logout(request)
    return redirect("custom_login")


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsSuperAdmin]


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsSuperAdmin]



class TaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsUser | IsAdmin | IsSuperAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.role == "SuperAdmin":
            return Task.objects.all()
        elif user.role == "Admin":
            return Task.objects.filter(assigned_to__role="User")
        else:  # User
            return Task.objects.filter(assigned_to=user)

class TaskCreateView(generics.CreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAdminOrSuperAdmin]

    def perform_create(self, serializer):
        serializer.save()


class TaskUpdateView(generics.UpdateAPIView):
    serializer_class = TaskSerializer
    queryset = Task.objects.all()
    permission_classes = [IsOwnerOrReadOnly | IsAdminOrSuperAdmin]

    def perform_update(self, serializer):
        if self.request.user.role == "User":
            serializer.save(assigned_to=self.request.user)
        else:
            serializer.save()



class TaskReportView(generics.ListAPIView):

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not hasattr(user, 'role'):
            return Task.objects.none()

        if user.role == "SuperAdmin":
            return Task.objects.filter(status="Completed")
        elif user.role == "Admin":
            return Task.objects.filter(status="Completed", assigned_to__role="User")
        else:  # User
            return Task.objects.filter(status="Completed", assigned_to=user)

@login_required
def dashboard(request):
    if request.user.role == "SuperAdmin":
        users = User.objects.all()
        tasks = Task.objects.all()
    elif request.user.role == "Admin":
        users = User.objects.filter(role="User")
        tasks = Task.objects.filter(assigned_to__in=users)
    else:
        users, tasks = [], []
    return render(request, "admin_panel/dashboard.html", {"users": users, "tasks": tasks})


@login_required
def user_create_page(request):
    if request.user.role != "SuperAdmin":
        messages.error(request, "Access denied!")
        return redirect("dashboard")
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "User created successfully!")
            return redirect("dashboard")
    else:
        form = UserForm()
    return render(request, "admin_panel/user_create.html", {"form": form})


@login_required
def user_delete(request, pk):
    if request.user.role != "SuperAdmin":
        messages.error(request, "Access denied!")
        return redirect("dashboard")
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        user.delete()
        messages.success(request, "User deleted successfully!")
        return redirect("dashboard")
    return render(request, "admin_panel/user_delete_confirm.html", {"user": user})

@login_required
def task_reports_page(request):
    if request.user.role == "SuperAdmin":
        reports = Task.objects.filter(status="Completed")
    elif request.user.role == "Admin":
        reports = Task.objects.filter(status="Completed", assigned_to__role="User")
    else:  # Users see only their own completed tasks
        reports = Task.objects.filter(status="Completed", assigned_to=request.user)
    return render(request, "admin_panel/reports.html", {"reports": reports})
