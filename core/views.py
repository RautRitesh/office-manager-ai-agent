from decimal import Decimal
from django.shortcuts import render, redirect
from .models import InventoryItem, TransactionLog, Vendor, FinancialConfig

def dashboard(request):
    # 1. Get or Create Config
    config = FinancialConfig.objects.first()
    if not config:
        config = FinancialConfig.objects.create()

    # --- HANDLE FORM SUBMISSION (Save Settings) ---
    if request.method == 'POST':
        # Update Limits
        config.weekly_budget_limit = request.POST.get('weekly_budget', config.weekly_budget_limit)
        config.max_transaction_limit = request.POST.get('max_limit', config.max_transaction_limit)
        
        # Update Active Status (Checkbox logic: if present, it's True; otherwise False)
        config.agent_active = 'agent_active' in request.POST
        
        config.save()
        return redirect('dashboard') # Reload page to show changes

    # 2. Get Data for UI
    current_spend = TransactionLog.get_weekly_spend()
    budget_remaining = config.weekly_budget_limit - Decimal(str(current_spend))
    
    inventory = InventoryItem.objects.all()
    low_stock_items = [i for i in inventory if i.is_low_stock()]
    recent_txs = TransactionLog.objects.select_related('vendor', 'item').order_by('-created_at')[:5]

    context = {
        'inventory': inventory,
        'low_stock_count': len(low_stock_items),
        'weekly_spend': current_spend,
        'budget_remaining': budget_remaining,
        'config': config,  # Pass the whole config object
        'transactions': recent_txs,
        'blacklisted_vendors': Vendor.objects.filter(is_blacklisted=True),
    }
    return render(request, 'core/dashboard.html', context)