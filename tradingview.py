
from flask import Flask, request, jsonify
from datetime import datetime, timezone
import os

app = Flask(__name__)

# Store incoming TradingView signals
signals = {}


@app.route("/webhook", methods=["POST"])
def tradingview_webhook():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    symbol = data.get("symbol")
    direction = data.get("direction", "").lower()

    if not symbol or direction not in ("buy", "sell", "neutral"):
        return jsonify({"error": "Invalid signal"}), 400

    signal = {
        "source": "TradingView",
        "symbol": symbol.upper(),
        "direction": direction,
        "price": data.get("price"),
        "time": datetime.now(timezone.utc).isoformat()
    }

    signals[symbol.upper()] = signal

    print("TradingView signal received:", signal)

    return jsonify({
        "status": "received",
        "signal": signal
    }), 200


@app.route("/signals", methods=["GET"])
def get_signals():
    return jsonify(signals)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "online"})


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080))
    )
