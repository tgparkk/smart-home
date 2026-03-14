from flask import Flask, render_template, jsonify
import paho.mqtt.client as mqtt
import json
import threading

app = Flask(__name__)

# 센서 데이터 저장
sensor_data = {
    "temperature": None,
    "humidity": None,
    "pressure": None,
    "battery": None,
    "linkquality": None,
}

# MQTT 설정
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
SENSOR_TOPIC = "zigbee2mqtt/aqara_temp_sensor"


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"MQTT 연결됨: {reason_code}")
    client.subscribe(SENSOR_TOPIC)


def on_message(client, userdata, msg):
    global sensor_data
    try:
        payload = json.loads(msg.payload.decode())
        for key in sensor_data:
            if key in payload:
                sensor_data[key] = payload[key]
    except json.JSONDecodeError:
        pass


mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/sensor")
def get_sensor():
    return jsonify(sensor_data)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
