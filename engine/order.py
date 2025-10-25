from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime
import uuid

@dataclass
class Order:
    order_id: str
    symbol: str
    side: str          # "buy" or "sell"
    order_type: str    # "limit", "market", "ioc", "fok"
    price: Decimal | None
    quantity: Decimal
    remaining: Decimal
    timestamp: datetime

    @staticmethod
    def create(symbol, side, order_type, quantity, price=None):
        return Order(
            order_id=str(uuid.uuid4()),
            symbol=symbol,
            side=side.lower(),
            order_type=order_type.lower(),
            price=Decimal(price) if price else None,
            quantity=Decimal(quantity),
            remaining=Decimal(quantity),
            timestamp=datetime.utcnow()
        )
