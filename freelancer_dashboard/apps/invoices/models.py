from django.db import models
from django.contrib.auth.models import User
from apps.projects.models import Client, Project


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='invoices')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='invoices')
    project = models.ForeignKey(
        Project, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='invoices'
    )
    invoice_number = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    notes = models.TextField(blank=True)
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def subtotal(self):
        """Calculates the sum of all invoice items."""
        return sum((item.total() for item in self.items.all()), 0)

    def tax_amount(self):
        """Calculates tax amount based on subtotal and tax percentage."""
        from decimal import Decimal
        return self.subtotal() * (Decimal(str(self.tax_percent)) / Decimal('100'))

    def total(self):
        """Calculates final total including tax."""
        return self.subtotal() + self.tax_amount()

    def __str__(self):
        return f"Invoice #{self.invoice_number}"

    class Meta:
        ordering = ['-created_at']


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=300)
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    rate = models.DecimalField(max_digits=10, decimal_places=2)

    def total(self):
        return self.quantity * self.rate

    def __str__(self):
        return self.description
