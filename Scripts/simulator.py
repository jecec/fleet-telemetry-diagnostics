import paho.mqtt.client as mqtt
import time, json
import numpy as np
from datetime import datetime
import sys
import random

seed = 77
usual, k, step_sigma, jitter = 82, 0.05, 0.5, 0.2

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
try:
    client.connect("localhost", 1883, 60)
except ConnectionRefusedError:
    print("Couldn't connect to the mqtt broker")
    sys.exit("Connection failed")
client.loop_start()

rng = random.Random(seed)

# Engine operations
machine_id = "ship_01"
channel = "engine_temp"
unit = "°C"

# Usual operations with mean reverting random walk + noise
state = usual
try:
    counter = 0 # Add persistence in case of disconnects
    while True:
        time.sleep(1)
        state += k * (usual - state) + rng.gauss(0, step_sigma)
        state_noisy = np.round((state + rng.gauss(0, jitter)), 2)
        msg = {"machine_id": machine_id, "value": state_noisy, "unit": unit, "channel": channel, "timestamp": datetime.now().isoformat("#", "seconds"), "seq": counter}
        client.publish(f"vessel/{machine_id}/{channel}", json.dumps(msg), qos=1)
        counter += 1
finally:
    client.loop_stop()
    client.disconnect()