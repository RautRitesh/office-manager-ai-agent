from typing import TypedDict, List, Optional

class Quote(TypedDict):
    vendor_id: int
    vendor_name: str
    price: float
    wallet_address: str
    reputation: int

class Order(TypedDict):
    item_id: int
    item_name: str
    quantity_needed: int
    selected_quote: Optional[Quote]
    status: str # 'PENDING', 'PAID', 'FAILED', 'SKIPPED'

class AgentState(TypedDict):
    orders: List[Order]
    logs: List[str]