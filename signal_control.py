MIN_TIME = 10
EXTRA_TIME = 30
EMERGENCY_TIME = 30

emergency_queue = []
active_emergency = None
emergency_start_time = 0

# 🔥 track if reduction already applied
emergency_processed = False

cycle_count = 0
rotation_order = []
current_index = 0


def set_emergency(direction):
    global emergency_queue, active_emergency, emergency_start_time, emergency_processed

    direction = direction.upper()

    # 🔥 OVERRIDE CURRENT IMMEDIATELY
    active_emergency = direction
    emergency_start_time = 0
    emergency_processed = False


def clear_emergency():
    global emergency_queue, active_emergency
    emergency_queue = []
    active_emergency = None


def generate_rotation(analyzed_data):
    sorted_data = sorted(analyzed_data,
                         key=lambda x: x["vehicle_count"],
                         reverse=True)
    return [item["direction"] for item in sorted_data]


def calculate_green_times(analyzed_data):
    total = sum(x["vehicle_count"] for x in analyzed_data)
    green_times = {}

    for item in analyzed_data:
        d = item["direction"]

        if total == 0:
            time = MIN_TIME
        else:
            time = MIN_TIME + (item["vehicle_count"] / total) * EXTRA_TIME

        green_times[d] = int(time)

    return green_times


def generate_signals(analyzed_data):
    global active_emergency, emergency_start_time, emergency_processed
    global rotation_order, current_index, cycle_count

    import time
    now = time.time()

    signals = {}

    # 🚨 EMERGENCY LOGIC
    if active_emergency:

        # start timer if not started
        if emergency_start_time == 0:
            emergency_start_time = now

        # check end
        if now - emergency_start_time >= EMERGENCY_TIME:
            active_emergency = None
            emergency_start_time = 0
            emergency_processed = False
        else:
            for item in analyzed_data:
                d = item["direction"]

                if d == active_emergency:
                    signals[d] = {
                        "state": "GREEN",
                        "green_time": EMERGENCY_TIME,
                        "reason": "EMERGENCY"
                    }
                else:
                    signals[d] = {
                        "state": "RED",
                        "green_time": 0,
                        "reason": "WAIT"
                    }

            return signals

    # 🔁 NORMAL MODE
    if cycle_count % 4 == 0 or not rotation_order:
        rotation_order = generate_rotation(analyzed_data)
        current_index = 0

    green_times = calculate_green_times(analyzed_data)
    current_dir = rotation_order[current_index]

    for item in analyzed_data:
        d = item["direction"]

        if d == current_dir:
            signals[d] = {
                "state": "GREEN",
                "green_time": green_times[d],
                "reason": "DENSITY"
            }
        else:
            signals[d] = {
                "state": "RED",
                "green_time": 0,
                "reason": "WAIT"
            }

    current_index = (current_index + 1) % 4
    cycle_count += 1

    return signals