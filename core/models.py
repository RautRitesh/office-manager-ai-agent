from django.db import models
from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta
from decimal import Decimal

class FinancialConfig(models.Model):
    """
    Singleton model to set the 'Brain' constraints for the Agent.
    """
    max_transaction_limit = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=50.00,
        help_text="Max USDC allowed per single transaction"
    )
    weekly_budget_limit = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=500.00,
        help_text="Max USDC allowed per week"
    )
    agent_active = models.BooleanField(default=True, help_text="Master switch to turn the agent on/off")
    
    def __str__(self):
        return "Agent Financial Configuration"

    class Meta:
        verbose_name_plural = "Financial Config"

class Vendor(models.Model):
    name = models.CharField(max_length=100)
    api_endpoint = models.URLField(help_text="The URL that returns 402 Payment Required")
    wallet_address = models.CharField(
        max_length=42, 
        help_text="Vendor's Circle/Arc Wallet Address (0x...)"
    )
    is_blacklisted = models.BooleanField(default=False)
    blacklist_reason = models.TextField(blank=True, null=True)
    reputation_score = models.IntegerField(default=100)

    def __str__(self):
        status = " (BLACKLISTED)" if self.is_blacklisted else ""
        return f"{self.name}{status}"

class InventoryItem(models.Model):
    name = models.CharField(max_length=100) # e.g., "Printer Paper (A4)"
    current_quantity = models.IntegerField(default=0)
    reorder_threshold = models.IntegerField(
        help_text="Agent triggers purchase when quantity drops below this"
    )
    last_restocked = models.DateTimeField(auto_now=True)

    def is_low_stock(self):
        return self.current_quantity <= self.reorder_threshold

    def __str__(self):
        return f"{self.name} ({self.current_quantity})"

class TransactionLog(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Agent Action'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('DISPUTED', 'Disputed (Auto-Email Sent)'),
    ]

    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE)
    vendor = models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True)
    amount_usdc = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_hash = models.CharField(
        max_length=66, 
        blank=True, 
        null=True,
        help_text="Circle/Arc Blockchain Tx Hash"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item.name} - ${self.amount_usdc} ({self.status})"

    @classmethod
    def get_weekly_spend(cls):
        start_week = timezone.now() - timedelta(days=7)
        total = cls.objects.filter(
            created_at__gte=start_week, 
            status='COMPLETED'
        ).aggregate(Sum('amount_usdc'))['amount_usdc__sum']
        return total or Decimal(0.00)