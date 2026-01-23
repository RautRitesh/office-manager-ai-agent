import os
import requests
import uuid
import random
import base64
import binascii
from django.db import models
from core.models import InventoryItem, Vendor, TransactionLog, FinancialConfig

# New imports for encryption
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes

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
    # Only get vendors that are NOT blacklisted
    vendors = Vendor.objects.filter(is_blacklisted=False)
    quotes = []
    
    for vendor in vendors:
        try:
            # --- x402 LOGIC SIMULATION ---
            simulated_status_code = 402 
            simulated_response_data = {
                "error": "Payment Required",
                "price_quote": {
                    "amount": round(2.50 + random.uniform(-1, 1), 2),
                    "currency": "USDC",
                    "valid_for_seconds": 300
                }
            }

            if simulated_status_code == 402:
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

def fetch_vendor_invoice(vendor_id, item_name, quoted_price):
    """
    Simulates requesting a formal invoice from the vendor.
    In a real scenario, this would call an API endpoint like /generate-invoice.
    """
    try:
        # Simulate a 10% chance of a "Bait and Switch" (Invoice is higher than quote)
        # This helps test the blacklisting logic.
        is_scam_attempt = (random.random() < 0.10) 
        
        if is_scam_attempt:
            # Vendor sneaks in a 50% markup
            invoice_price = round(quoted_price * 1.5, 2)
        else:
            # Invoice matches the quote (Legitimate behavior)
            invoice_price = quoted_price
            
        return invoice_price
    except Exception as e:
        print(f"Error fetching invoice: {e}")
        return None

# --- CIRCLE SECURITY HELPER ---

def generate_entity_secret_ciphertext(api_key, entity_secret_hex):
    """
    1. Fetches the Entity Public Key from Circle.
    2. Encrypts the Entity Secret locally using RSA-OAEP.
    """
    try:
        # 1. Get Public Key
        pub_key_url = "https://api.circle.com/v1/w3s/config/entity/publicKey"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        response = requests.get(pub_key_url, headers=headers)
        if response.status_code != 200:
            print(f"❌ FAILED to fetch Public Key: {response.text}")
            return None
        
        public_key_pem = response.json()['data']['publicKey']
        
        # 2. Prepare Keys
        public_key = serialization.load_pem_public_key(public_key_pem.encode())
        secret_bytes = bytes.fromhex(entity_secret_hex)

        # 3. Encrypt
        ciphertext = public_key.encrypt(
            secret_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        # 4. Return Base64 String
        return base64.b64encode(ciphertext).decode('utf-8')
        
    except Exception as e:
        print(f"🔥 ENCRYPTION ERROR: {e}")
        return None

# --- CIRCLE PAYMENTS (REAL) ---

def execute_circle_payment(amount, to_address):
    print(f"💳 ATTEMPTING PAYMENT: ${amount} to {to_address}...")
    
    api_key = os.getenv("CIRCLE_API_KEY")
    wallet_id = os.getenv("CIRCLE_WALLET_ID")
    entity_secret_hex = os.getenv("CIRCLE_ENTITY_SECRET") # Expecting HEX now
    usdc_token_id = os.getenv("USDC_TOKEN_ID") 

    if not api_key:
        print("⚠️  No API Key found. Returning MOCK SUCCESS.")
        return f"mock-tx-{uuid.uuid4()}", "success"
    
    # GENERATE FRESH CIPHERTEXT
    print("🔐 Generating fresh Entity Ciphertext...")
    entity_secret_ciphertext = generate_entity_secret_ciphertext(api_key, entity_secret_hex)
    
    if not entity_secret_ciphertext:
        return None, "Encryption Failed (Check .env for valid HEX secret)"

    url = "https://api.circle.com/v1/w3s/developer/transactions/transfer"
    
    payload = {
        "idempotencyKey": str(uuid.uuid4()),
        "entitySecretCiphertext": entity_secret_ciphertext, # Freshly generated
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
        if response.status_code in [200,201]:
            tx_id = response.json()['data']['id']
            print(f"✅ PAYMENT SUCCESS: {tx_id}")
            return tx_id, "success"
        else:
            error_msg = response.text
            print(f"❌ PAYMENT FAILED: {error_msg}")
            return None, f"Circle API Error: {error_msg}"
    except Exception as e:
        print(f"🔥 CRITICAL ERROR: {str(e)}")
        return None, str(e)