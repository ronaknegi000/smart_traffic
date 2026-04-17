history = []

def log_cycle(traffic, signals):
    history.append({
        "traffic": traffic,
        "signals": signals
    })

def compute_stats():
    if not history:
        return {
            "avg_waiting_time": 0,
            "most_congested": "-"
        }

    latest = history[-1]  # ✅ latest cycle only

    most_congested = max(
        latest["traffic"],
        key=lambda x: x["vehicle_count"]
    )["direction"]

    avg_wait = sum(x["waiting_time"] for x in latest["traffic"]) / 4

    return {
        "avg_waiting_time": round(avg_wait, 2),
        "most_congested": most_congested
    }