import csv
import json
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import render
from accounts.models import User
from accounts.permissions import role_required
from activities.models import Activity
from customers.models import Customer
from leads.models import Lead
from opportunities.models import Opportunity
from tickets.models import Ticket


@login_required
def dashboard(request):
    if request.user.role == User.Role.SUPPORT:
        customers = Customer.objects.filter(tickets__assigned_to=request.user).distinct()
        tickets = Ticket.objects.filter(assigned_to=request.user).exclude(status__in=[Ticket.Status.RESOLVED, Ticket.Status.CLOSED])
        context = {"total_customers": customers.count(), "open_tickets": tickets.count(),
                   "pending_tasks": Activity.objects.filter(user=request.user, status=Activity.Status.PENDING).count(),
                   "support_dashboard": True}
        return render(request, "reports/dashboard.html", context)
    leads = Lead.objects.all()
    opportunities = Opportunity.objects.all()
    tasks = Activity.objects.filter(status=Activity.Status.PENDING)
    customers = Customer.objects.all()
    tickets = Ticket.objects.all()
    if request.user.role == User.Role.EXECUTIVE:
        leads = leads.filter(assigned_to=request.user)
        opportunities = opportunities.filter(owner=request.user)
        tasks = tasks.filter(user=request.user)
        customers = customers.filter(owner=request.user)
        tickets = tickets.filter(customer__owner=request.user)
    sources = list(leads.values("source").annotate(total=Count("id")).order_by("source"))
    stages = list(opportunities.values("stage").annotate(total=Sum("expected_value")).order_by("stage"))
    sales = list(opportunities.filter(stage=Opportunity.Stage.WON).annotate(month=TruncMonth("close_date")).values("month").annotate(total=Sum("expected_value")).order_by("month"))
    context = {
        "total_customers": customers.count(),
        "new_leads": leads.filter(status=Lead.Status.NEW).count(),
        "open_opportunities": opportunities.exclude(stage__in=[Opportunity.Stage.WON, Opportunity.Stage.LOST]).count(),
        "open_tickets": tickets.exclude(status__in=[Ticket.Status.RESOLVED, Ticket.Status.CLOSED]).count(),
        "pending_tasks": tasks.count(),
        "sources_json": json.dumps(_chart_data(sources, "source", "total")),
        "stages_json": json.dumps(_chart_data(stages, "stage", "total")),
        "sales_json": json.dumps({"labels": [row["month"].strftime("%Y-%m") if row["month"] else "Unscheduled" for row in sales],
                                  "values": [float(row["total"] or 0) for row in sales]}),
        "sales_dashboard": True,
    }
    return render(request, "reports/dashboard.html", context)


def _chart_data(rows, key, value):
    return {"labels": [row[key] for row in rows], "values": [float(row[value] or 0) for row in rows]}


@login_required
@role_required(User.Role.ADMIN, User.Role.MANAGER)
def report_index(request):
    return render(request, "reports/index.html")


@login_required
@role_required(User.Role.ADMIN, User.Role.MANAGER)
def export_csv(request, dataset):
    models = {
        "leads": (Lead, ("name", "email", "source", "status", "assigned_to__username", "created_on")),
        "customers": (Customer, ("company_name", "industry", "phone", "city", "created_on")),
        "tickets": (Ticket, ("title", "customer__company_name", "priority", "status", "assigned_to__username", "created_on")),
    }
    if dataset not in models:
        from django.http import Http404
        raise Http404
    model, fields = models[dataset]
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="%s.csv"' % dataset
    writer = csv.writer(response)
    writer.writerow([field.split("__")[-1] for field in fields])
    for row in model.objects.values_list(*fields).iterator():
        writer.writerow(row)
    return response
