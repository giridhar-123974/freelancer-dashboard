from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import datetime
import json
from apps.projects.models import Project, Client
from apps.invoices.models import Invoice
from apps.timetracker.models import TimeEntry


def _invoice_total(inv):
    """Safe helper — calculates invoice total from prefetched items."""
    return sum(item.quantity * item.rate for item in inv.items.all())


@login_required
def dashboard(request):

    user = request.user
    today = timezone.now().date()
    month_start = today.replace(day=1)
    week_start = today - datetime.timedelta(days=today.weekday())

    # ── KPI Counts ──────────────────────────────────────────────────────────
    active_projects = Project.objects.filter(user=user, status='active').count()
    total_clients = Client.objects.filter(user=user).count()

    # ── Revenue: This Month ──────────────────────────────────────────────────
    # "This month" = invoices issued (created) in the current calendar month
    # that have been paid. Using issue_date (auto_now_add) is stable and
    # consistent with the revenue chart logic below.
    month_paid_qs = (
        Invoice.objects
        .filter(user=user, status='paid', issue_date__gte=month_start)
        .prefetch_related('items')
    )
    month_revenue = sum(_invoice_total(inv) for inv in month_paid_qs)

    # ── Pending / Unpaid amount ──────────────────────────────────────────────
    pending_invoices = (
        Invoice.objects
        .filter(user=user, status__in=['draft', 'sent', 'overdue'])
        .prefetch_related('items')
    )
    pending_amount = sum(_invoice_total(inv) for inv in pending_invoices)

    # ── Unpaid invoices issued THIS month (card subtitle) ────────────────────
    month_pending_count = Invoice.objects.filter(
        user=user,
        status__in=['draft', 'sent', 'overdue'],
        issue_date__gte=month_start
    ).count()

    # ── Hours tracked this week ──────────────────────────────────────────────
    week_entries = TimeEntry.objects.filter(
        user=user, start_time__date__gte=week_start
    ).select_related('project')
    week_minutes = sum(e.duration_minutes() for e in week_entries)
    week_hours = round(week_minutes / 60, 1)

    # ── Revenue chart: last 6 months ─────────────────────────────────────────
    revenue_labels = []
    revenue_data = []
    
    # Start from 5 months ago
    current_month_start = today.replace(day=1)
    for i in range(5, -1, -1):
        # Calculate target month manually to avoid external libraries
        target_year = current_month_start.year
        target_month = current_month_start.month - i
        while target_month <= 0:
            target_month += 12
            target_year -= 1
        
        month_date = datetime.date(target_year, target_month, 1)
        
        # Calculate end of month
        if target_month == 12:
            month_end = datetime.date(target_year, 12, 31)
        else:
            month_end = datetime.date(target_year, target_month + 1, 1) - datetime.timedelta(days=1)

        chart_invoices = (
            Invoice.objects
            .filter(user=user, status='paid', issue_date__gte=month_date, issue_date__lte=month_end)
            .prefetch_related('items')
        )
        amount = float(sum(_invoice_total(inv) for inv in chart_invoices))
        revenue_labels.append(month_date.strftime('%b %Y'))
        revenue_data.append(amount)

    # ── Project status distribution ──────────────────────────────────────────
    project_status = {
        'active':    Project.objects.filter(user=user, status='active').count(),
        'completed': Project.objects.filter(user=user, status='completed').count(),
        'paused':    Project.objects.filter(user=user, status='paused').count(),
        'cancelled': Project.objects.filter(user=user, status='cancelled').count(),
    }

    # ── Weekly time data (Mon–Sun) ───────────────────────────────────────────
    weekly_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    weekly_data = [0.0] * 7
    for entry in week_entries:
        weekday = entry.start_time.weekday()  # 0=Mon … 6=Sun
        weekly_data[weekday] += entry.duration_minutes() / 60
    weekly_data = [round(h, 1) for h in weekly_data]

    # ── Client revenue breakdown (all-time paid) ─────────────────────────────
    client_rev_labels = []
    client_rev_data = []
    all_clients = Client.objects.filter(user=user)
    for client in all_clients:
        client_invoices = (
            Invoice.objects
            .filter(user=user, client=client, status='paid')
            .prefetch_related('items')
        )
        amount = float(sum(_invoice_total(inv) for inv in client_invoices))
        if amount > 0:
            client_rev_labels.append(client.name)
            client_rev_data.append(amount)

    # ── Success rate ─────────────────────────────────────────────────────────
    total_projects = Project.objects.filter(user=user).count()
    completed_projects = project_status['completed']
    success_rate = (
        round(completed_projects / total_projects * 100, 1)
        if total_projects > 0 else None
    )

    # ── Recent data ──────────────────────────────────────────────────────────
    recent_projects = (
        Project.objects.filter(user=user).select_related('client').order_by('-created_at')[:5]
    )
    recent_invoices = (
        Invoice.objects.filter(user=user)
        .select_related('client')
        .prefetch_related('items')
        .order_by('-created_at')[:5]
    )
    recent_time_entries = (
        TimeEntry.objects.filter(user=user).select_related('project').order_by('-start_time')[:8]
    )

    context = {
        'page_title':              'Dashboard',
        'active_projects':         active_projects,
        'total_clients':           total_clients,
        'total_projects':          total_projects,
        'completed_projects':      completed_projects,
        'month_revenue':           month_revenue,
        'pending_amount':          pending_amount,
        'week_hours':              week_hours,
        'success_rate':            success_rate,
        'pending_invoices_count':  pending_invoices.count(),
        'month_pending_count':     month_pending_count,
        'revenue_labels':          json.dumps(revenue_labels),
        'revenue_data':            json.dumps(revenue_data),
        'project_status':          json.dumps(project_status),
        'weekly_time_labels':      json.dumps(weekly_labels),
        'weekly_time_data':        json.dumps(weekly_data),
        'client_rev_labels':       json.dumps(client_rev_labels),
        'client_rev_data':         json.dumps(client_rev_data),
        'recent_projects':         recent_projects,
        'recent_invoices':         recent_invoices,
        'recent_time_entries':     recent_time_entries,
    }
    return render(request, 'dashboard/index.html', context)


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing/index.html', {'page_title': 'LancerFlow - The AI-Powered Workspace for Elite Freelancers'})
