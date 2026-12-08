
import os
import requests
from datetime import datetime, timezone

BASE_URL = "https://api.coingecko.com/api/v3"

API_KEY = os.getenv("COINGECKO_API_KEY")


def get_headers():
    headers = {
        "accept": "application/json"
    }

    if API_KEY:
        headers["x-cg-demo-api-key"] = API_KEY

    return headers


def get_market_data(page=1, per_page=250):
    """
    Retrieve independent cryptocurrency market data.
    """

    url = f"{BASE_URL}/coins/markets"

    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": page,
        "sparkline": "false",
        "price_change_percentage": "1h,24h,7d"
    }

    try:
        response = requests.get(
            url,
            headers=get_headers(),
            params=params,
            timeout=20
        )

        response.raise_for_status()

        coins = response.json()

        results = []

        for coin in coins:
            results.append({
                "source": "CoinGecko",
                "id": coin.get("id"),
                "name": coin.get("name"),
                "symbol": coin.get("symbol", "").upper(),
                "price": coin.get("current_price"),
                "market_cap": coin.get("market_cap"),
                "volume_24h": coin.get("total_volume"),
                "change_1h": coin.get(
                    "price_change_percentage_1h_in_currency"
                ),
                "change_24h": coin.get(
                    "price_change_percentage_24h"
                ),
                "change_7d": coin.get(
                    "price_change_percentage_7d_in_currency"
                ),
                "last_updated": coin.get("last_updated")
            })

        return results

    except requests.exceptions.RequestException as error:
        print("CoinGecko API error:", error)
        return []


def get_top_movers(limit=20):
    """
    Rank coins by their reported 1-hour percentage change.
    """

    coins = get_market_data()

    movers = [
        coin for coin in coins
        if coin["change_1h"] is not None
    ]

    movers.sort(
        key=lambda coin: coin["change_1h"],
        reverse=True
    )

    return movers[:limit]


def display_top_movers():
    print("\nCOINGECKO TOP MOMENTUM MARKETS")
    print("Updated:", datetime.now(timezone.utc).isoformat())

    for coin in get_top_movers():
        print(
            f'{coin["symbol"]} | '
            f'Price: {coin["price"]} | '
            f'1H: {coin["change_1h"]}% | '
            f'24H: {coin["change_24h"]}% | '
            f'Volume: {coin["volume_24h"]}'
        )


if __name__ == "__main__":
    display_top_movers()
