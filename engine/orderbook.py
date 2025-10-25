from decimal import Decimal
from collections import deque
from datetime import datetime
import heapq, uuid

class OrderBook:
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.bids = {}  # price -> deque[Order]
        self.asks = {}
        self.bid_prices = []
        self.ask_prices = []
        self.trades = []

    def _best_bid(self):
        while self.bid_prices and -self.bid_prices[0] not in self.bids:
            heapq.heappop(self.bid_prices)
        return -self.bid_prices[0] if self.bid_prices else None

    def _best_ask(self):
        while self.ask_prices and self.ask_prices[0] not in self.asks:
            heapq.heappop(self.ask_prices)
        return self.ask_prices[0] if self.ask_prices else None

    def get_bbo(self):
        return {"bid": self._best_bid(), "ask": self._best_ask()}

    def _add_to_book(self, order):
        book = self.bids if order.side == "buy" else self.asks
        prices = self.bid_prices if order.side == "buy" else self.ask_prices
        price_key = -order.price if order.side == "buy" else order.price
        if order.price not in book:
            book[order.price] = deque()
            heapq.heappush(prices, price_key)
        book[order.price].append(order)

    def _record_trade(self, price, qty, maker, taker):
        trade = {
            "timestamp": datetime.utcnow().isoformat(),
            "symbol": self.symbol,
            "trade_id": str(uuid.uuid4()),
            "price": str(price),
            "quantity": str(qty),
            "aggressor_side": taker.side,
            "maker_order_id": maker.order_id,
            "taker_order_id": taker.order_id,
        }
        self.trades.append(trade)
        return trade

    def match(self, incoming):
        trades = []
        if incoming.side == "buy":
            while incoming.remaining > 0:
                best_ask = self._best_ask()
                if not best_ask:
                    break
                if incoming.order_type != "market" and incoming.price < best_ask:
                    break
                level = self.asks[best_ask]
                while level and incoming.remaining > 0:
                    resting = level[0]
                    trade_qty = min(incoming.remaining, resting.remaining)
                    resting.remaining -= trade_qty
                    incoming.remaining -= trade_qty
                    trades.append(self._record_trade(resting.price, trade_qty, resting, incoming))
                    if resting.remaining <= 0:
                        level.popleft()
                if not level:
                    del self.asks[best_ask]
        else:
            while incoming.remaining > 0:
                best_bid = self._best_bid()
                if not best_bid:
                    break
                if incoming.order_type != "market" and incoming.price > best_bid:
                    break
                level = self.bids[best_bid]
                while level and incoming.remaining > 0:
                    resting = level[0]
                    trade_qty = min(incoming.remaining, resting.remaining)
                    resting.remaining -= trade_qty
                    incoming.remaining -= trade_qty
                    trades.append(self._record_trade(resting.price, trade_qty, resting, incoming))
                    if resting.remaining <= 0:
                        level.popleft()
                if not level:
                    del self.bids[best_bid]
        # Post-processing
        if incoming.order_type == "limit" and incoming.remaining > 0:
            self._add_to_book(incoming)
        elif incoming.order_type == "fok" and incoming.remaining > 0:
            return []
        return trades
