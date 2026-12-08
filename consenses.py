
from datetime import datetime, timezone

# Three independent market judges
JUDGES = [
    "TradingView",
    "Coinbase",
    "CoinGecko"
]

def normalize_signal(signal):
    if not signal:
        return "NEUTRAL"

    signal = signal.upper()

    if signal in ("BUY", "BULLISH"):
        return "BUY"

    if signal in ("SELL", "BEARISH"):
        return "SELL"

    return "NEUTRAL"


def evaluate_consensus(signals):
    """
    Compare three judges.
    Two matching directional signals create consensus.
    Three matching signals create high confidence.
    """

    votes = {}

    for judge in JUDGES:
        direction = normalize_signal(
            signals.get(judge)
        )

        votes[judge] = direction

    buy_votes = list(votes.values()).count("BUY")
    sell_votes = list(votes.values()).count("SELL")

    if buy_votes >= 2:
        direction = "BUY"
        agreement = buy_votes

    elif sell_votes >= 2:
        direction = "SELL"
        agreement = sell_votes

    else:
        direction = "NO CONSENSUS"
        agreement = max(buy_votes, sell_votes)

    if agreement == 3:
        confidence = "HIGH"

    elif agreement == 2:
        confidence = "QUALIFIED"

    else:
        confidence = "NONE"

    return {
        "direction": direction,
        "confidence": confidence,
        "votes": votes,
        "buy_votes": buy_votes,
        "sell_votes": sell_votes,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }


if __name__ == "__main__":

    # Example market signals
    example_signals = {
        "TradingView": "BUY",
        "Coinbase": "BUY",
        "CoinGecko": "SELL"
    }

    result = evaluate_consensus(example_signals)

    print("\nCRYPTO AI JUDGE RESULTS")
    print("----------------------")
    print("Direction:", result["direction"])
    print("Confidence:", result["confidence"])
    print("Votes:", result["votes"])
    print("Buy votes:", result["buy_votes"])
    print("Sell votes:", result["sell_votes"])
