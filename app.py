from flask import Flask, jsonify, render_template
import time

import sensors
import detector
import signal_control
import analytics

app = Flask(__name__)

current_data = None
current_signals = None
last_update_time = 0

waiting_time = {"N": 0, "S": 0, "E": 0, "W": 0}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/traffic")
def traffic_data():
    global current_data, current_signals, last_update_time, waiting_time

    now = time.time()
    emergency_active = signal_control.active_emergency is not None

    should_update = False

    if current_data is None:
        should_update = True
    elif emergency_active:
        should_update = True
    else:
        current_green_time = 20
        if current_signals:
            for d in current_signals:
                if current_signals[d]["state"] == "GREEN":
                    current_green_time = current_signals[d]["green_time"]
                    break

        if now - last_update_time > current_green_time:
            should_update = True

    if should_update:

        raw = sensors.get_all_sensor_data()
        analyzed = detector.analyze(raw)

        for item in analyzed:
            d = item["direction"]
            item["waiting_time"] = waiting_time[d]

        signals = signal_control.generate_signals(analyzed)

        # 🚨 apply reduction only once
        if signal_control.active_emergency and not signal_control.emergency_processed:
            for item in analyzed:
                if item["direction"] == signal_control.active_emergency:
                    item["vehicle_count"] = max(0, item["vehicle_count"] - 20)
            signal_control.emergency_processed = True

        current_green_time = 20
        for d in signals:
            if signals[d]["state"] == "GREEN":
                current_green_time = signals[d]["green_time"]

        for d in waiting_time:
            if signals[d]["state"] == "RED":
                waiting_time[d] += current_green_time
            else:
                waiting_time[d] = 0

        analytics.log_cycle(analyzed, signals)

        current_data = analyzed
        current_signals = signals
        last_update_time = now

    stats = analytics.compute_stats()

    return jsonify({
        "traffic": current_data,
        "signals": current_signals,
        "stats": stats
    })


@app.route("/api/emergency/<direction>")
def set_emergency(direction):
    signal_control.set_emergency(direction)
    global last_update_time
    last_update_time = 0
    return jsonify({"status": "Emergency Activated"})


@app.route("/api/emergency/clear")
def clear_emergency():
    signal_control.clear_emergency()
    return jsonify({"status": "Emergency Cleared"})


if __name__ == "__main__":
    app.run(debug=True)