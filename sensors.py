import random
import datetime

DIRECTIONS = ["N", "S", "E", "W"]

def get_vehicle_count():
    hour = datetime.datetime.now().hour

    # Peak hours
    if 8 <= hour <= 10 or 17 <= hour <= 20:
        return random.randint(60, 100)
    elif 12 <= hour <= 15:
        return random.randint(30, 60)
    else:
        return random.randint(5, 30)

def read_sensor(direction):
    return {
        "direction": direction,
        "vehicle_count": get_vehicle_count(),
        "timestamp": datetime.datetime.now().isoformat(),
        "event": "NORMAL"
    }

def get_all_sensor_data():
    return [read_sensor(d) for d in DIRECTIONS]