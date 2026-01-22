from django.contrib import admin
from .models import FinancialConfig, Vendor, InventoryItem, TransactionLog

# Register your models here.
admin.site.register(FinancialConfig)
admin.site.register(Vendor)
admin.site.register(InventoryItem)
admin.site.register(TransactionLog)