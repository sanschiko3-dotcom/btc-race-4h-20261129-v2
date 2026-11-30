import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars


SYMBOL = "CBBTC"
USDC = 1_000_000
MIN_NOTIONAL = 100 * USDC
MAX_SLIPPAGE_BPS = 100
COOLDOWN_BARS = 10

closes = []
ema60 = None
next_client = 1
pending = {}
sleeves = {}


def on_hello(state):
    global closes, ema60, next_client, pending, sleeves
    closes = []
    ema60 = None
    next_client = 1
    pending = {}
    sleeves = {
        "A": {"cash": 600 * USDC, "qty": 0, "entry": None, "last_sell": -1000000},
        "B": {"cash": 400 * USDC, "qty": 0, "entry": None, "last_sell": -1000000},
    }


def _fill_value(fill, names, default=None):
    for name in names:
        value = fill.get(name)
        if value is not None:
            try:
                return int(value)
            except (TypeError, ValueError):
                pass
    return default


def _fill_price(fill):
    for name in ("price", "fill_price", "price_units"):
        value = fill.get(name)
        if value is not None:
            try:
                return int(value)
            except (TypeError, ValueError):
                pass
    return None


def _apply_fills(batch):
    for fill in batch.get("fills", []):
        client_id = fill.get("client_id")
        order = pending.pop(client_id, None)
        if order is None:
            continue
        status = fill.get("status")
        if status is not None and status not in ("filled", "fill", "executed", "ok", "accepted"):
            continue
        sleeve = sleeves[order["sleeve"]]
        qty = _fill_value(fill, ("qty", "qty_units"), order.get("qty", 0))
        quote = _fill_value(
            fill,
            ("quote_units", "cost_quote_units", "proceeds_quote_units", "notional_quote_units"),
            order.get("notional", 0),
        )
        price = _fill_price(fill)
        if order["side"] == "buy":
            sleeve["cash"] = max(0, sleeve["cash"] - quote)
            sleeve["qty"] += qty
            sleeve["entry"] = price
        else:
            sleeve["cash"] += quote
            sleeve["qty"] = max(0, sleeve["qty"] - qty)
            sleeve["entry"] = None if sleeve["qty"] == 0 else sleeve["entry"]
            if sleeve["qty"] == 0:
                sleeve["last_sell"] = len(closes)


def _client(sleeve):
    global next_client
    client_id = sleeve + str(next_client)
    next_client += 1
    return client_id


def _buy(sleeve_name, notional):
    client_id = _client(sleeve_name)
    pending[client_id] = {"sleeve": sleeve_name, "side": "buy", "notional": notional}
    return {
        "side": "buy",
        "client_id": client_id,
        "symbol": SYMBOL,
        "notional_quote_units": notional,
        "max_slippage_bps": MAX_SLIPPAGE_BPS,
    }


def _sell(sleeve_name, qty):
    client_id = _client(sleeve_name)
    pending[client_id] = {"sleeve": sleeve_name, "side": "sell", "qty": qty}
    return {
        "side": "sell",
        "client_id": client_id,
        "symbol": SYMBOL,
        "qty": qty,
        "max_slippage_bps": MAX_SLIPPAGE_BPS,
    }


def on_batch(state, batch):
    global ema60
    bar = batch["bars"][0] if batch.get("bars") else None
    if bar is None:
        return []
    close = int(bar["c"])
    closes.append(close)
    ema60 = close if ema60 is None else (close * 2 + ema60 * 59) // 61
    _apply_fills(batch)

    if state.warming_up or len(closes) < 31:
        return []

    momentum_delta = (close - closes[-31]) * 10_000
    orders = []
    a = sleeves["A"]
    b = sleeves["B"]
    pending_a = any(order["sleeve"] == "A" for order in pending.values())
    pending_b = any(order["sleeve"] == "B" for order in pending.values())

    if not pending_a:
        if a["qty"] and momentum_delta < -30 * closes[-31]:
            orders.append(_sell("A", a["qty"]))
        elif not a["qty"] and momentum_delta > 30 * closes[-31] and len(closes) - a["last_sell"] >= COOLDOWN_BARS and a["cash"] >= MIN_NOTIONAL:
            orders.append(_buy("A", a["cash"]))

    if len(closes) >= 10 and not pending_b:
        if b["qty"]:
            change = (close - b["entry"]) * 10_000 if b["entry"] else 0
            if b["entry"] and (change >= 40 * b["entry"] or change <= -20 * b["entry"]):
                orders.append(_sell("B", b["qty"]))
        elif len(closes) - b["last_sell"] >= COOLDOWN_BARS and close > ema60 and (max(closes[-10:]) - close) * 10_000 >= 15 * close:
            notional = b["cash"] // 2
            if notional >= MIN_NOTIONAL:
                orders.append(_buy("B", notional))
    return orders


makefun_bars.run(on_batch, on_hello=on_hello)
