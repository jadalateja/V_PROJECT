from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import User
from accounts.permissions import role_required
from customers.models import Note
from .forms import TicketForm
from .models import Ticket, TicketHistory

TICKET_STAFF = (User.Role.ADMIN, User.Role.MANAGER, User.Role.SUPPORT)


@login_required
@role_required(*TICKET_STAFF)
def ticket_list(request):
    qs = Ticket.objects.select_related("customer", "assigned_to")
    if request.user.role == User.Role.SUPPORT:
        qs = qs.filter(assigned_to=request.user)
    return render(request, "tickets/ticket_list.html", {"tickets": qs.order_by("-created_on")})


@login_required
@role_required(*TICKET_STAFF)
def ticket_create(request):
    form = TicketForm(request.POST or None)
    if request.user.role == User.Role.SUPPORT:
        form.fields["assigned_to"].initial = request.user
        form.fields["assigned_to"].disabled = True
    if request.method == "POST" and form.is_valid():
        ticket = form.save(commit=False)
        if request.user.role == User.Role.SUPPORT:
            ticket.assigned_to = request.user
        with transaction.atomic():
            ticket.save()
            TicketHistory.objects.create(ticket=ticket, new_status=ticket.status, changed_by=request.user)
        messages.success(request, "Ticket created.")
        return redirect("ticket_list")
    return render(request, "form.html", {"form": form, "title": "Create ticket"})


@login_required
@role_required(*TICKET_STAFF)
def ticket_edit(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.user.role == User.Role.SUPPORT and ticket.assigned_to_id != request.user.id:
        raise PermissionDenied
    old_status = ticket.status
    form = TicketForm(request.POST or None, instance=ticket)
    if request.user.role == User.Role.SUPPORT:
        form.fields["assigned_to"].disabled = True
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        if request.user.role == User.Role.SUPPORT:
            updated.assigned_to = request.user
        with transaction.atomic():
            updated.save()
            if old_status != updated.status:
                TicketHistory.objects.create(ticket=updated, old_status=old_status, new_status=updated.status, changed_by=request.user)
        messages.success(request, "Ticket updated.")
        return redirect("ticket_list")
    return render(request, "form.html", {
        "form": form, "title": "Update ticket",
        "notes": Note.objects.filter(entity_type="ticket", entity_id=pk),
        "note_entity_type": "ticket", "note_entity_id": pk,
    })
