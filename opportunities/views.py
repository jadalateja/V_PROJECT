from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import User
from accounts.permissions import role_required
from customers.models import Customer, Note
from .forms import OpportunityForm
from .models import Opportunity

SALES = (User.Role.ADMIN, User.Role.MANAGER, User.Role.EXECUTIVE)


@login_required
@role_required(*SALES)
def pipeline(request):
    qs = Opportunity.objects.select_related("customer", "lead", "owner")
    if request.user.role == User.Role.EXECUTIVE:
        qs = qs.filter(owner=request.user)
    groups = []
    for value, label in Opportunity.Stage.choices:
        items = qs.filter(stage=value)
        total = sum((item.expected_value for item in items), 0)
        groups.append({"stage": value, "label": label, "items": items, "total": total})
    return render(request, "opportunities/pipeline.html", {"groups": groups})


@login_required
@role_required(*SALES)
def opportunity_create(request):
    form = OpportunityForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        opportunity = form.save(commit=False)
        if opportunity.stage == Opportunity.Stage.WON and opportunity.customer is None:
            form.add_error("customer", "Choose a customer before marking this opportunity won.")
            return render(request, "form.html", {"form": form, "title": "Add opportunity"})
        opportunity.owner = request.user
        opportunity.save()
        return redirect("pipeline")
    return render(request, "form.html", {"form": form, "title": "Add opportunity"})


@login_required
@role_required(*SALES)
def opportunity_edit(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and opportunity.owner_id != request.user.id:
        raise PermissionDenied
    old_stage = opportunity.stage
    form = OpportunityForm(request.POST or None, instance=opportunity, user=request.user)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        if updated.stage == Opportunity.Stage.WON and updated.customer is None:
            if updated.lead:
                with transaction.atomic():
                    updated.customer = Customer.objects.create(
                        company_name=updated.lead.name,
                        owner=updated.owner,
                    )
                    updated.save()
            else:
                form.add_error("customer", "Choose a customer before marking this opportunity won.")
                return render(request, "form.html", {"form": form, "title": "Edit opportunity"})
        else:
            updated.save()
        if old_stage != updated.stage and updated.stage == Opportunity.Stage.WON:
            messages.success(request, "Opportunity won and linked to a customer.")
        return redirect("pipeline")
    return render(request, "form.html", {
        "form": form, "title": "Edit opportunity",
        "notes": Note.objects.filter(entity_type="opportunity", entity_id=pk),
        "note_entity_type": "opportunity", "note_entity_id": pk,
    })


@login_required
@role_required(*SALES)
def opportunity_delete(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and opportunity.owner_id != request.user.id:
        raise PermissionDenied
    if request.method == "POST":
        opportunity.delete()
        return redirect("pipeline")
    return render(request, "confirm_delete.html", {"object": opportunity, "title": "Delete opportunity"})
