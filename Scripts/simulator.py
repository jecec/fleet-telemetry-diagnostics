import paho.mqtt.client as mqtt
import time
import json
import signal
from datetime import datetime, timezone
import os
import random

seed = 77
usual, k, step_sigma, jitter = 82, 0.05, 0.5, 0.2

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

host_name = os.environ.get("MQTT_HOST", "localhost") # Fetching the hostname, required inside a container
client.connect_async(host_name, 1883, 60)

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected with result code {reason_code}")

def handle_sigterm(signum, frame):
    print("Received SIGTERM, shutting down gracefully...")
    raise SystemExit
signal.signal(signal.SIGTERM, handle_sigterm) # Listen for signal of termination

client.on_connect = on_connect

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
        state_noisy = round((state + rng.gauss(0, jitter)), 2)
        msg = {"machine_id": machine_id, "value": state_noisy, "unit": unit, "channel": channel, "timestamp": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"), "seq": counter}
        client.publish(f"vessel/{machine_id}/{channel}", json.dumps(msg), qos=1)
        counter += 1
except KeyboardInterrupt:
    pass
finally:
    client.loop_stop()
    client.disconnect()