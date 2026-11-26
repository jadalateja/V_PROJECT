import csv
import io
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.db import transaction
from accounts.models import User
from accounts.permissions import role_required
from customers.models import Note
from opportunities.models import Opportunity
from .forms import LeadAssignmentForm, LeadForm
from .models import Lead

SALES = (User.Role.ADMIN, User.Role.MANAGER, User.Role.EXECUTIVE)


@login_required
@role_required(*SALES)
def lead_list(request):
    qs = Lead.objects.select_related("assigned_to")
    if request.user.role == User.Role.EXECUTIVE:
        qs = qs.filter(assigned_to=request.user)
    if request.GET.get("status"):
        qs = qs.filter(status=request.GET["status"])
    return render(request, "leads/lead_list.html", {
        "page_obj": Paginator(qs.order_by("-created_on"), 20).get_page(request.GET.get("page")),
        "statuses": Lead.Status.choices,
        "executives": User.objects.filter(role=User.Role.EXECUTIVE, is_active=True),
    })


@login_required
@role_required(*SALES)
def lead_create(request):
    form = LeadForm(request.POST or None)
    if request.user.role == User.Role.EXECUTIVE:
        form.fields["assigned_to"].initial = request.user
        form.fields["assigned_to"].disabled = True
    if request.method == "POST" and form.is_valid():
        lead = form.save(commit=False)
        if request.user.role == User.Role.EXECUTIVE:
            lead.assigned_to = request.user
        lead.save()
        messages.success(request, "Lead created.")
        return redirect("lead_list")
    return render(request, "form.html", {"form": form, "title": "Add lead"})


@login_required
@role_required(*SALES)
def lead_edit(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and lead.assigned_to_id != request.user.id:
        raise PermissionDenied
    form = LeadForm(request.POST or None, instance=lead)
    if request.user.role == User.Role.EXECUTIVE:
        form.fields["assigned_to"].disabled = True
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        if request.user.role == User.Role.EXECUTIVE:
            obj.assigned_to = request.user
        obj.save()
        return redirect("lead_list")
    return render(request, "form.html", {"form": form, "title": "Edit lead"})


@login_required
@role_required(User.Role.ADMIN, User.Role.MANAGER)
def lead_assign(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == "POST":
        form = LeadAssignmentForm(request.POST)
        if form.is_valid():
            lead.assigned_to = form.cleaned_data["assigned_to"]
            lead.save(update_fields=["assigned_to"])
            messages.success(request, "Lead assignment updated.")
        else:
            messages.error(request, "Choose an active Sales Executive or leave the lead unassigned.")
    return redirect("lead_list")


@login_required
@role_required(*SALES)
def lead_convert(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and lead.assigned_to_id != request.user.id:
        raise PermissionDenied
    if lead.status != Lead.Status.QUALIFIED:
        messages.error(request, "Only qualified leads can be converted.")
        return redirect("lead_list")
    if request.method == "POST":
        opportunity = Opportunity.objects.filter(lead=lead).first()
        if opportunity is None:
            opportunity = Opportunity.objects.create(
                lead=lead, stage=Opportunity.Stage.QUALIFIED, expected_value=0,
                owner=lead.assigned_to,
            )
        lead.status = Lead.Status.CONVERTED
        lead.save(update_fields=["status"])
        return redirect("opportunity_edit", pk=opportunity.pk)
    return render(request, "confirm_action.html", {"title": "Convert lead", "message": "Create an opportunity from this qualified lead?"})


@login_required
@role_required(*SALES)
def lead_import(request):
    if request.method == "POST" and request.FILES.get("csv_file"):
        uploaded = request.FILES["csv_file"]
        if uploaded.size > 2 * 1024 * 1024:
            messages.error(request, "CSV file must be 2 MB or smaller.")
            return redirect("lead_list")
        try:
            text = uploaded.read().decode("utf-8-sig")
            rows = csv.DictReader(io.StringIO(text))
            if not {"name", "email", "source"}.issubset(rows.fieldnames or []):
                raise ValueError("CSV must include name, email and source columns.")
            with transaction.atomic():
                for row in rows:
                    lead = Lead(name=row["name"], email=row.get("email", ""), source=row.get("source", "Other"))
                    if request.user.role == User.Role.EXECUTIVE:
                        lead.assigned_to = request.user
                    lead.full_clean()
                    lead.save()
            messages.success(request, "Leads imported.")
        except (UnicodeDecodeError, csv.Error, ValueError, ValidationError, KeyError) as exc:
            messages.error(request, "Could not import CSV: " + str(exc))
        return redirect("lead_list")
    return render(request, "leads/import.html")
