from decimal import Decimal
from django.shortcuts import render, redirect
from .models import InventoryItem, TransactionLog, Vendor, FinancialConfig

def dashboard(request):
    # 1. Get or Create Config
    config = FinancialConfig.objects.first()
    if not config:
        config = FinancialConfig.objects.create()

    # --- HANDLE FORM SUBMISSION ---
    if request.method == 'POST':
        form_id = request.POST.get('form_id')

        if form_id == 'config':
            # Update Financial Limits
            config.weekly_budget_limit = request.POST.get('weekly_budget', config.weekly_budget_limit)
            config.max_transaction_limit = request.POST.get('max_limit', config.max_transaction_limit)
            
            # Update Active Status (Checkbox logic: if present, it's True; otherwise False)
            config.agent_active = 'agent_active' in request.POST
            config.save()

        elif form_id == 'inventory':
            # Update Inventory Thresholds
            # We iterate through all items and check if a corresponding input exists in the POST data
            inventory_items = InventoryItem.objects.all()
            for item in inventory_items:
                # The input name in HTML is 'threshold_{item.id}'
                new_threshold = request.POST.get(f'threshold_{item.id}')
                if new_threshold:
                    try:
                        item.reorder_threshold = int(new_threshold)
                        item.save()
                    except ValueError:
                        pass # Ignore invalid inputs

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
        'config': config,
        'transactions': recent_txs,
        'blacklisted_vendors': Vendor.objects.filter(is_blacklisted=True),
    }
    return render(request, 'core/dashboard.html', context)