"""Local-development MQTT bridge; production must use per-device TLS credentials."""

import json
import os
import time

import paho.mqtt.client as mqtt
import requests

BROKER = os.getenv("MQTT_HOST", "mosquitto")
API_URL = os.getenv("API_URL", "http://api:8000")


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        raise RuntimeError(f"MQTT connection failed: {reason_code}")
    client.subscribe("rd/v1/+/+/telemetry", qos=1)


def on_message(client, userdata, message):
    try:
        decoded = json.loads(message.payload)
        readings = decoded if isinstance(decoded, list) else decoded["readings"]
        response = requests.post(
            f"{API_URL}/v1/signals",
            json={"readings": readings},
            timeout=5,
        )
        response.raise_for_status()
    except (ValueError, KeyError, requests.RequestException) as error:
        # The broker will retain delivery according to its QoS/session policy;
        # malformed telemetry is made visible rather than acknowledged as valid.
        print(f"Rejected MQTT payload on {message.topic}: {error}", flush=True)
        client.publish(
            "rd/v1/ingest/errors",
            json.dumps({"topic": message.topic, "error": str(error)}),
            qos=1,
        )


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="rd-local-ingest")
    client.on_connect = on_connect
    client.on_message = on_message
    while True:
        try:
            client.connect(BROKER, int(os.getenv("MQTT_PORT", "1883")), keepalive=45)
            client.loop_forever()
        except OSError as error:
            print(f"MQTT unavailable: {error}; retrying in 3 seconds", flush=True)
            time.sleep(3)


if __name__ == "__main__":
    main()
