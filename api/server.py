from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from engine.matching_engine import MatchingEngine
import asyncio
import json

app = FastAPI(title="Crypto Matching Engine")

engine = MatchingEngine()
marketdata_clients = []
trade_clients = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/order")
async def submit_order(order: dict):
    result = engine.process_order(order)
    # Broadcast trade updates
    for t in result["trades"]:
        await broadcast_trade(t)
    await broadcast_marketdata(order["symbol"])
    return result

async def broadcast_marketdata(symbol):
    book = engine.get_book(symbol)
    bbo = book.get_bbo()
    data = {
        "timestamp": str(asyncio.get_event_loop().time()),
        "symbol": symbol,
        "bbo": bbo
    }
    for ws in marketdata_clients:
        await ws.send_text(json.dumps(data))

async def broadcast_trade(trade):
    for ws in trade_clients:
        await ws.send_text(json.dumps(trade))

@app.websocket("/ws/marketdata")
async def ws_marketdata(ws: WebSocket):
    await ws.accept()
    marketdata_clients.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        marketdata_clients.remove(ws)

@app.websocket("/ws/trades")
async def ws_trades(ws: WebSocket):
    await ws.accept()
    trade_clients.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        trade_clients.remove(ws)
