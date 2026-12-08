
import asyncio
import json
import time
import urllib.request
import websockets

COINBASE_API = "https://api.exchange.coinbase.com"
WS_URL = "wss://ws-feed.exchange.coinbase.com"

SCAN_INTERVAL = 60
MAX_RESULTS = 20

prices = {}
history = {}


def get_coinbase_products():
    url = COINBASE_API + "/products"

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "CryptoScalperAI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        products = json.loads(response.read())

    return [
        p["id"] for p in products
        if p.get("quote_currency") in ("USD", "USDC")
        and p.get("status") == "online"
        and p.get("trading_disabled") is False
    ]


def record_price(pair, price):
    now = time.time()

    if pair not in history:
        history[pair] = []

    history[pair].append((now, price))

    history[pair] = [
        item for item in history[pair]
        if now - item[0] <= 3600
    ]

    prices[pair] = price


def calculate_momentum(pair):
    records = history.get(pair, [])

    if len(records) < 2:
        return None

    now = time.time()
    current = records[-1][1]

    def change_over(seconds):
        previous = next(
            (p for t, p in records if t >= now - seconds),
            None
        )

        if previous is None or previous <= 0:
            return None

        return ((current - previous) / previous) * 100

    return {
        "pair": pair,
        "price": current,
        "1m": change_over(60),
        "5m": change_over(300),
        "15m": change_over(900)
    }


async def scan_market():
    products = get_coinbase_products()

    print(f"Monitoring {len(products)} Coinbase markets")

    async with websockets.connect(
        WS_URL,
        ping_interval=20
    ) as ws:

        await ws.send(json.dumps({
            "type": "subscribe",
            "product_ids": products,
            "channels": ["ticker"]
        }))

        while True:
            try:
                message = json.loads(await ws.recv())

                if message.get("type") != "ticker":
                    continue

                pair = message.get("product_id")
                price = float(message.get("price", 0))

                if price > 0:
                    record_price(pair, price)

                now = time.time()

                if int(now) % SCAN_INTERVAL < 2:
                    results = []

                    for symbol in list(prices):
                        result = calculate_momentum(symbol)

                        if result and result["1m"] is not None:
                            results.append(result)

                    results.sort(
                        key=lambda x: x["1m"],
                        reverse=True
                    )

                    print("\nTOP MOMENTUM MARKETS")

                    for item in results[:MAX_RESULTS]:
                        print(item)

            except Exception as error:
                print("Scanner error:", error)
                await asyncio.sleep(5)


if __name__ == "__main__":
    print("Crypto Scalper AI starting...")
    asyncio.run(scan_market())
