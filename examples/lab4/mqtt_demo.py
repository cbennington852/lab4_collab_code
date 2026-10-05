import time
import paho.mqtt.client as mqtt

IP_ADDR = "129.101.132.209"

# Define what happens when we connect to the broker
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Successfully connected to the MQTT broker!")
    else:
        print(f"Failed to connect. Reason code: {reason_code}")

# 1. Create a client instance using the mandatory v2 API specification
client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)

# 2. Assign the connect callback function
client.on_connect = on_connect

# 3. Connect to a public test broker (or use your own broker IP/domain)
# Arguments: broker_address, port, keepalive
client.connect(IP_ADDR, 1883, 60)

# 4. Start a background network loop to manage connection handshake and traffic
client.loop_start()

# Give the client a brief moment to finish connecting
time.sleep(1)

# 5. Send a message
# Arguments: topic, payload (your message), qos (Quality of Service)
topic = "test/helloworld"
message = "Hello, this is a test MQTT message!"

result = client.publish(topic, payload=message, qos=1)

# Ensure the message was sent before stopping
result.wait_for_publish()
print(f"Sent: '{message}' to topic: '{topic}'")

# 6. Clean up the connection gracefully
client.loop_stop()
client.disconnect()
