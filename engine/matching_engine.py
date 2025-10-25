from .orderbook import OrderBook
from .order import Order

class MatchingEngine:
    def __init__(self):
        self.books = {}

    def get_book(self, symbol):
        if symbol not in self.books:
            self.books[symbol] = OrderBook(symbol)
        return self.books[symbol]

    def process_order(self, data: dict):
        order = Order.create(
            symbol=data["symbol"],
            side=data["side"],
            order_type=data["order_type"],
            quantity=data["quantity"],
            price=data.get("price")
        )
        book = self.get_book(order.symbol)
        trades = book.match(order)
        bbo = book.get_bbo()
        return {"order_id": order.order_id, "trades": trades, "bbo": bbo}
