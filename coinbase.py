
import asyncio
import json
import urllib.request
import websockets

API_URL = "https://api.exchange.coinbase.com/products"
WS_URL = "wss://ws-feed.exchange.coinbase.com"


def get_products():
    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "CryptoScalperAI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        products = json.loads(response.read())

    return [
        p["id"] for p in products
        if p.get("quote_currency") in ("USD", "USDC")
        and p.get("status") == "online"
        and not p.get("trading_disabled", False)
    ]


async def stream_prices(callback):
    products = get_products()

    print(f"Connected to {len(products)} Coinbase markets")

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
            message = json.loads(await ws.recv())

            if message.get("type") == "ticker":
                callback({
                    "pair": message.get("product_id"),
                    "price": float(message.get("price", 0)),
                    "volume_24h": float(
                        message.get("volume_24h", 0)
                    )
                })


if __name__ == "__main__":
    def display(data):
        print(data)

    asyncio.run(stream_prices(display))
