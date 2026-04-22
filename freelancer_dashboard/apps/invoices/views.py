from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Sum
import datetime
from .models import Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemFormSet
from .pdf_generator import generate_invoice_pdf
from apps.projects.models import Client, Project


def generate_invoice_number(user):
    count = Invoice.objects.filter(user=user).count() + 1
    year = datetime.date.today().year
    return f"INV-{year}-{count:04d}"


@login_required
def invoice_list(request):
    status_filter = request.GET.get('status', 'all')
    invoices = (
        Invoice.objects.filter(user=request.user)
        .select_related('client', 'project')
        .prefetch_related('items')
    )
    if status_filter != 'all':
        invoices = invoices.filter(status=status_filter)

    # Summary card totals — fetch with items prefetched to avoid N+1 queries
    all_invoices = Invoice.objects.filter(user=request.user).prefetch_related('items')
    total_amount   = sum(inv.total() for inv in all_invoices)
    paid_amount    = sum(inv.total() for inv in all_invoices if inv.status == 'paid')
    pending_amount = sum(inv.total() for inv in all_invoices if inv.status in ('draft', 'sent'))
    overdue_amount = sum(inv.total() for inv in all_invoices if inv.status == 'overdue')

    context = {
        'invoices':       invoices,
        'status_filter':  status_filter,
        'total_amount':   total_amount,
        'paid_amount':    paid_amount,
        'pending_amount': pending_amount,
        'overdue_amount': overdue_amount,
        'page_title':     'Invoices',
    }
    return render(request, 'invoices/list.html', context)


@login_required
def invoice_create(request):
    if request.method == 'POST':
        form = InvoiceForm(request.user, request.POST)
        formset = InvoiceItemFormSet(request.POST, prefix='items')
        if form.is_valid() and formset.is_valid():
            invoice = form.save(commit=False)
            invoice.user = request.user
            invoice.save()
            formset.instance = invoice
            formset.save()
            messages.success(request, f'Invoice {invoice.invoice_number} created!')
            return redirect('invoice_detail', pk=invoice.pk)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = InvoiceForm(request.user, initial={'invoice_number': generate_invoice_number(request.user)})
        formset = InvoiceItemFormSet(prefix='items')

    return render(request, 'invoices/create.html', {
        'form': form,
        'formset': formset,
        'page_title': 'New Invoice',
    })


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    return render(request, 'invoices/detail.html', {
        'invoice': invoice,
        'page_title': f'Invoice #{invoice.invoice_number}',
    })


@login_required
def invoice_edit(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    if request.method == 'POST':
        form = InvoiceForm(request.user, request.POST, instance=invoice)
        formset = InvoiceItemFormSet(request.POST, instance=invoice, prefix='items')
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Invoice updated!')
            return redirect('invoice_detail', pk=pk)
    else:
        form = InvoiceForm(request.user, instance=invoice)
        formset = InvoiceItemFormSet(instance=invoice, prefix='items')

    return render(request, 'invoices/create.html', {
        'form': form,
        'formset': formset,
        'invoice': invoice,
        'page_title': 'Edit Invoice',
    })


@login_required
def invoice_delete(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    if request.method == 'POST':
        num = invoice.invoice_number
        invoice.delete()
        messages.success(request, f'Invoice {num} deleted.')
        return redirect('invoice_list')
    return redirect('invoice_list')


@login_required
def invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
    generate_invoice_pdf(response, invoice)
    return response


@login_required
def invoice_mark_paid(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    if request.method == 'POST':
        invoice.status = 'paid'
        invoice.save()
        messages.success(request, f'Invoice {invoice.invoice_number} marked as paid!')
    return redirect('invoice_detail', pk=pk)
