from langgraph.graph import StateGraph, END

# RELATIVE IMPORTS
from .state import AgentState
from .tools import check_inventory_needs, get_vendor_quotes, execute_circle_payment
from .llm import analyze_quotes_with_llm, draft_dispute_email

from core.models import InventoryItem, Vendor, TransactionLog, FinancialConfig

# --- NODE 1: SCANNER ---
def inventory_scan(state: AgentState):
    """Scans inventory and creates a to-do list."""
    orders = check_inventory_needs()
    # Start the log fresh for a new run
    new_logs = [f"🔍 SCAN: Found {len(orders)} items below threshold."]
    return {"orders": orders, "logs": new_logs}

# --- NODE 2: SOURCER ---
def sourcing_strategy(state: AgentState):
    """Gets quotes and asks Groq to pick the best one."""
    updated_orders = []
    
    # [CRITICAL FIX] Retrieve existing logs instead of overwriting them
    logs = state.get("logs", [])
    
    config = FinancialConfig.objects.first()
    max_limit = config.max_transaction_limit if config else 50.00
    
    # Handle case where no orders exist
    if not state.get("orders"):
        logs.append("⏭️ SOURCER: No orders to process. Skipping.")
        return {"orders": [], "logs": logs}

    for order in state["orders"]:
        quotes = get_vendor_quotes(order["item_name"])
        
        if not quotes:
            order["status"] = "FAILED"
            logs.append(f"❌ SOURCE: No vendors available for {order['item_name']}.")
        else:
            logs.append(f"🧠 THINKING: Analyzing {len(quotes)} quotes for {order['item_name']}...")
            decision = analyze_quotes_with_llm(order["item_name"], quotes, float(max_limit))
            
            selected_id = decision.get("selected_vendor_id")
            reasoning = decision.get("reasoning")
            
            if selected_id:
                quote = next((q for q in quotes if q['vendor_id'] == selected_id), None)
                if quote:
                    order["selected_quote"] = quote
                    logs.append(f"✅ DECISION: {reasoning}")
                else:
                    logs.append(f"⚠️ ERROR: LLM selected ID {selected_id} but it wasn't found.")
            else:
                order["status"] = "SKIPPED"
                logs.append(f"⛔ SKIP: Groq rejected all quotes. Reason: {reasoning}")
        
        updated_orders.append(order)
            
    return {"orders": updated_orders, "logs": logs}

# --- NODE 3: EXECUTOR ---
def execution_layer(state: AgentState):
    """Pays via Circle and handles failures/disputes."""
    updated_orders = []
    
    # [CRITICAL FIX] Retrieve existing logs
    logs = state.get("logs", [])
    
    if not state.get("orders"):
        return {"orders": [], "logs": logs}
    
    for order in state["orders"]:
        if order.get("selected_quote") and order["status"] == "PENDING":
            quote = order["selected_quote"]
            item_obj = InventoryItem.objects.get(id=order['item_id'])
            vendor_obj = Vendor.objects.get(id=quote['vendor_id'])
            
            # Execute Payment
            tx_id, status = execute_circle_payment(quote['price'], quote['wallet_address'])
            
            if status == "success":
                # SUCCESS
                TransactionLog.objects.create(
                    item=item_obj, vendor=vendor_obj, amount_usdc=quote['price'],
                    transaction_hash=tx_id, status='COMPLETED'
                )
                # Restock Inventory
                item_obj.current_quantity += order['quantity_needed']
                item_obj.save()
                
                order["status"] = "PAID"
                logs.append(f"💰 PAID: Sent {quote['price']} USDC to {vendor_obj.name}. Restocked {item_obj.name}.")
            else:
                # FAILURE HANDLING
                
                # Check specifically for Insufficient Funds (Circle Code 155258 or keyword)
                if "insufficient" in status.lower() or "155258" in str(status):
                    # Internal Error (Wallet empty) - DO NOT BLACKLIST
                    TransactionLog.objects.create(
                        item=item_obj, vendor=vendor_obj, amount_usdc=quote['price'],
                        status='FAILED' 
                    )
                    
                    order["status"] = "FAILED"
                    logs.append(f"⚠️ PAYMENT FAILED: Insufficient funds in wallet. Vendor {vendor_obj.name} was NOT blocked.")
                
                else:
                    # External Error (Vendor Fault/API Error) - BLACKLIST
                    email_body = draft_dispute_email(vendor_obj.name, status, quote['price'])
                    
                    TransactionLog.objects.create(
                        item=item_obj, vendor=vendor_obj, amount_usdc=quote['price'],
                        status='DISPUTED'
                    )
                    
                    vendor_obj.is_blacklisted = True
                    vendor_obj.blacklist_reason = f"Payment Error: {status}"
                    vendor_obj.save()
                    
                    order["status"] = "FAILED"
                    logs.append(f"📧 DISPUTE SENT: {email_body[:50]}...")
                    logs.append(f"🚫 BLACKLIST: Vendor {vendor_obj.name} blocked.")

        updated_orders.append(order)

    return {"orders": updated_orders, "logs": logs}

# --- BUILD GRAPH ---
workflow = StateGraph(AgentState)
workflow.add_node("scanner", inventory_scan)
workflow.add_node("sourcer", sourcing_strategy)
workflow.add_node("executor", execution_layer)

workflow.set_entry_point("scanner")
workflow.add_edge("scanner", "sourcer")
workflow.add_edge("sourcer", "executor")
workflow.add_edge("executor", END)

app = workflow.compile()