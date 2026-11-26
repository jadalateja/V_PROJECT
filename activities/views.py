from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import User
from accounts.permissions import role_required
from .forms import ActivityForm
from .models import Activity

STAFF = (User.Role.ADMIN, User.Role.MANAGER, User.Role.EXECUTIVE, User.Role.SUPPORT)


@login_required
@role_required(*STAFF)
def activity_list(request):
    qs = Activity.objects.select_related("user", "customer", "lead")
    if request.user.role in (User.Role.EXECUTIVE, User.Role.SUPPORT):
        qs = qs.filter(user=request.user)
    return render(request, "activities/activity_list.html", {"activities": qs.order_by("due_date")})


@login_required
@role_required(*STAFF)
def activity_create(request):
    form = ActivityForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        activity = form.save(commit=False)
        activity.user = request.user
        activity.save()
        messages.success(request, "Activity saved.")
        return redirect("activity_list")
    return render(request, "form.html", {"form": form, "title": "Add activity"})


@login_required
@role_required(*STAFF)
def activity_edit(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    if request.user.role in (User.Role.EXECUTIVE, User.Role.SUPPORT) and activity.user_id != request.user.id:
        raise PermissionDenied
    form = ActivityForm(request.POST or None, instance=activity, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Activity updated.")
        return redirect("activity_list")
    return render(request, "form.html", {"form": form, "title": "Edit activity"})


@login_required
@role_required(*STAFF)
def activity_delete(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    if request.user.role in (User.Role.EXECUTIVE, User.Role.SUPPORT) and activity.user_id != request.user.id:
        raise PermissionDenied
    if request.method == "POST":
        activity.delete()
        return redirect("activity_list")
    return render(request, "confirm_delete.html", {"object": activity, "title": "Delete activity"})
