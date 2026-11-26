from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.models import User
from accounts.permissions import role_required
from activities.models import Activity
from opportunities.models import Opportunity
from tickets.models import Ticket
from leads.models import Lead
from .forms import ContactForm, CustomerForm, NoteForm
from .models import Contact, Customer, Note

SALES = (User.Role.ADMIN, User.Role.MANAGER, User.Role.EXECUTIVE)
ALL_STAFF = SALES + (User.Role.SUPPORT,)


@login_required
@role_required(*ALL_STAFF)
def customer_list(request):
    qs = Customer.objects.all()
    if request.user.role == User.Role.EXECUTIVE:
        qs = qs.filter(owner=request.user)
    elif request.user.role == User.Role.SUPPORT:
        qs = qs.filter(tickets__assigned_to=request.user).distinct()
    for field in ("company_name", "city", "industry"):
        value = request.GET.get(field, "").strip()
        if value:
            qs = qs.filter(**{field + "__icontains": value})
    page = Paginator(qs.order_by("-created_on"), 15).get_page(request.GET.get("page"))
    return render(request, "customers/customer_list.html", {"page_obj": page})


@login_required
@role_required(*SALES)
def customer_create(request):
    form = CustomerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        customer = form.save(commit=False)
        if request.user.role == User.Role.EXECUTIVE:
            customer.owner = request.user
        customer.save()
        messages.success(request, "Customer created.")
        return redirect("customer_detail", pk=customer.pk)
    return render(request, "form.html", {"form": form, "title": "Add customer"})


@login_required
@role_required(*ALL_STAFF)
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and customer.owner_id != request.user.id:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    if request.user.role == User.Role.SUPPORT and not customer.tickets.filter(assigned_to=request.user).exists():
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    note_form = NoteForm(request.POST or None)
    if request.method == "POST" and "add_note" in request.POST and note_form.is_valid() and request.user.role in SALES:
        note = note_form.save(commit=False)
        note.entity_type, note.entity_id, note.created_by = "customer", customer.pk, request.user
        note.save()
        return redirect("customer_detail", pk=pk)
    opportunities = Opportunity.objects.filter(customer=customer)
    activities = Activity.objects.filter(customer=customer)
    if request.user.role == User.Role.EXECUTIVE:
        opportunities = opportunities.filter(owner=request.user)
        activities = activities.filter(user=request.user)
    return render(request, "customers/customer_detail.html", {
        "customer": customer, "notes": Note.objects.filter(entity_type="customer", entity_id=pk),
        "note_form": note_form, "opportunities": opportunities,
        "tickets": Ticket.objects.filter(customer=customer), "activities": activities,
    })


@login_required
@role_required(*SALES)
def lead_detail(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and lead.assigned_to_id != request.user.id:
        raise PermissionDenied
    return render(request, "leads/lead_detail.html", {
        "lead": lead,
        "notes": Note.objects.filter(entity_type="lead", entity_id=pk),
    })


@login_required
@role_required(*ALL_STAFF)
@require_POST
def note_add(request, entity_type, entity_id):
    from opportunities.models import Opportunity as OpportunityModel
    from tickets.models import Ticket as TicketModel

    entities = {
        "customer": (Customer, "customer_detail", ALL_STAFF),
        "lead": (Lead, "lead_detail", SALES),
        "opportunity": (OpportunityModel, "opportunity_edit", SALES),
        "ticket": (TicketModel, "ticket_edit", (User.Role.ADMIN, User.Role.MANAGER, User.Role.SUPPORT)),
    }
    if entity_type not in entities:
        from django.http import Http404
        raise Http404
    model, route, allowed = entities[entity_type]
    if request.user.role not in allowed:
        raise PermissionDenied
    obj = get_object_or_404(model, pk=entity_id)
    if request.user.role == User.Role.EXECUTIVE:
        owns = (entity_type == "customer" and obj.owner_id == request.user.id)
        owns = owns or (entity_type == "lead" and obj.assigned_to_id == request.user.id)
        owns = owns or (entity_type == "opportunity" and obj.owner_id == request.user.id)
        if not owns:
            raise PermissionDenied
    if request.user.role == User.Role.SUPPORT:
        owns = entity_type == "ticket" and obj.assigned_to_id == request.user.id
        owns = owns or (entity_type == "customer" and obj.tickets.filter(assigned_to=request.user).exists())
        if not owns:
            raise PermissionDenied
    form = NoteForm(request.POST)
    if form.is_valid():
        note = form.save(commit=False)
        note.entity_type, note.entity_id, note.created_by = entity_type, entity_id, request.user
        note.save()
        messages.success(request, "Note added.")
    else:
        messages.error(request, "Enter note text before saving.")
    return redirect(route, pk=entity_id)


@login_required
@role_required(*SALES)
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and customer.owner_id != request.user.id:
        raise PermissionDenied
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Customer updated.")
        return redirect("customer_detail", pk=pk)
    return render(request, "form.html", {"form": form, "title": "Edit customer"})


@login_required
@role_required(*SALES)
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and customer.owner_id != request.user.id:
        raise PermissionDenied
    if request.method == "POST":
        customer.delete()
        messages.success(request, "Customer deleted.")
        return redirect("customer_list")
    return render(request, "confirm_delete.html", {"object": customer, "title": "Delete customer"})


@login_required
@role_required(*SALES)
def contact_create(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)
    if request.user.role == User.Role.EXECUTIVE and customer.owner_id != request.user.id:
        raise PermissionDenied
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        contact = form.save(commit=False)
        contact.customer = customer
        contact.save()
        return redirect("customer_detail", pk=customer.pk)
    return render(request, "form.html", {"form": form, "title": "Add contact"})


@login_required
@role_required(*SALES)
def contact_edit(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and contact.customer.owner_id != request.user.id:
        raise PermissionDenied
    form = ContactForm(request.POST or None, instance=contact)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("customer_detail", pk=contact.customer_id)
    return render(request, "form.html", {"form": form, "title": "Edit contact"})


@login_required
@role_required(*SALES)
def contact_delete(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.user.role == User.Role.EXECUTIVE and contact.customer.owner_id != request.user.id:
        raise PermissionDenied
    customer_id = contact.customer_id
    if request.method == "POST":
        contact.delete()
        return redirect("customer_detail", pk=customer_id)
    return render(request, "confirm_delete.html", {"object": contact, "title": "Delete contact"})
