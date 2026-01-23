import os
import requests
import uuid
import random
from django.db import models
from core.models import InventoryItem, Vendor, TransactionLog, FinancialConfig

# --- INVENTORY TOOLS ---

def check_inventory_needs():
    low_stock_items = InventoryItem.objects.filter(current_quantity__lte=models.F('reorder_threshold'))
    orders = []
    for item in low_stock_items:
        orders.append({
            "item_id": item.id,
            "item_name": item.name,
            "quantity_needed": 10, # Always reorder 10 buffer
            "selected_quote": None,
            "status": "PENDING"
        })
    return orders

def get_vendor_quotes(item_name):
    vendors = Vendor.objects.filter(is_blacklisted=False)
    quotes = []
    
    for vendor in vendors:
        try:
            # --- x402 LOGIC SIMULATION ---
            # In a real app, you would do: response = requests.get(vendor.api_endpoint)
            # Here, we simulate that the Vendor API returns a 402 "Payment Required" status
            # containing the price information in the headers or body.
            
            simulated_status_code = 402 
            simulated_response_data = {
                "error": "Payment Required",
                "price_quote": {
                    "amount": round(12.50 + random.uniform(-2, 5), 2),
                    "currency": "USDC",
                    "valid_for_seconds": 300
                }
            }

            if simulated_status_code == 402:
                # The Agent "Understanding" the 402 error
                price = simulated_response_data['price_quote']['amount']
                
                quotes.append({
                    "vendor_id": vendor.id,
                    "vendor_name": vendor.name,
                    "price": price,
                    "wallet_address": vendor.wallet_address,
                    "reputation": vendor.reputation_score
                })
            # -----------------------------
            
        except Exception:
            continue
            
    return quotes

# --- CIRCLE PAYMENTS (ARC TESTNET) ---

def execute_circle_payment(amount, to_address):
    api_key = os.getenv("CIRCLE_API_KEY")
    wallet_id = os.getenv("CIRCLE_WALLET_ID")
    entity_secret = os.getenv("CIRCLE_ENTITY_SECRET")
    usdc_token_id = os.getenv("USDC_TOKEN_ID") 

    if not api_key:
        return f"mock-tx-{uuid.uuid4()}", "success"

    url = "https://api.circle.com/v1/w3s/developer/transactions/transfer"
    
    payload = {
        "idempotencyKey": str(uuid.uuid4()),
        "entitySecretCiphertext": entity_secret,
        "amounts": [str(amount)],
        "destinationAddress": to_address,
        "feeLevel": "MEDIUM",
        "tokenId": usdc_token_id, 
        "walletId": wallet_id
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json()['data']['id'], "success"
        else:
            return None, f"Circle API Error: {response.text}"
    except Exception as e:
        return None, str(e)