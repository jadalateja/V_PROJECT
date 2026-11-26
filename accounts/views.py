from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import UserCreateForm, UserRoleForm
from .models import User
from .permissions import role_required


@login_required
@role_required(User.Role.ADMIN)
def user_list(request):
    return render(request, "accounts/user_list.html", {"users": User.objects.order_by("username")})


@login_required
@role_required(User.Role.ADMIN)
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User created successfully.")
        return redirect("user_list")
    return render(request, "form.html", {"form": form, "title": "Create user"})


@login_required
@role_required(User.Role.ADMIN)
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserRoleForm(request.POST or None, instance=user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User and role updated.")
        return redirect("user_list")
    return render(request, "form.html", {"form": form, "title": "Edit user and role"})
