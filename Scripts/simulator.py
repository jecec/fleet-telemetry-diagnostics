import paho.mqtt.client as mqtt
import time, json, dataclasses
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
machine_id = 1999
channel = "engine_temp"

# Usual operations with mean reverting random walk + noise
state = usual
for _ in range(360):
    time.sleep(1)
    state += k * (usual - state) + rng.gauss(0, step_sigma)
    state_noisy = state + rng.gauss(0, jitter)
    msg = {"machine_id": machine_id, "value": state_noisy}
    client.publish(f"vessel/{channel}", json.dumps(msg), qos=1)

client.loop_stop()
client.disconnect()