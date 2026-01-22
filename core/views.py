from decimal import Decimal
from django.shortcuts import render
from .models import InventoryItem, TransactionLog, Vendor, FinancialConfig

def dashboard(request):
    # 1. Get financial health
    config = FinancialConfig.objects.first()
    if not config:
        config = FinancialConfig.objects.create() # Create default if none exists
    
    current_spend = TransactionLog.get_weekly_spend()
    
    # FIX: Convert everything to Decimal before subtracting
    # config.weekly_budget_limit is already a Decimal
    budget_remaining = config.weekly_budget_limit - Decimal(str(current_spend))

    # 2. Get Inventory Status
    inventory = InventoryItem.objects.all()
    low_stock_items = [i for i in inventory if i.is_low_stock()]

    # 3. Get Recent Activity
    recent_txs = TransactionLog.objects.select_related('vendor', 'item').order_by('-created_at')[:5]

    context = {
        'inventory': inventory,
        'low_stock_count': len(low_stock_items),
        'weekly_spend': current_spend,
        'budget_remaining': budget_remaining,
        'budget_limit': config.weekly_budget_limit,
        'transactions': recent_txs,
        'blacklisted_vendors': Vendor.objects.filter(is_blacklisted=True),
    }
    return render(request, 'core/dashboard.html', context)