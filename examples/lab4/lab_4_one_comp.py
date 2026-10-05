
"""
1. Go to start
    1.1 BILL is the dice robot.
    1.2 BILL Picks up Dice.
    1.3 BILL Send Communicate Offset. 
    1.4 DJ Receive Communication Offset.
2. Bill goes to meeting point + offset
    2.1 DJ goes to meeting point minus (90 mm in Y axis) + offset
    2.2 BILL infroms DJ it is done moving
    2.3 DJ infroms Bill it is done moving
    2.4 DJ goes for dap up. 
    2.5 DJ grabs dice
    2.6 DJ inform BILL about grab
3. BILL infers DJ's grab
    3.1 BILL releases dice
    3.2 BILL moves away in y position
    3.3 BILL decides new random position
    3.4 BILL communicates new position to DJ.
    3.5 Repeat step 2 with BILL and DJ swapped. 
4. After done three times
    4.1 BILL puts dice on home positon with 90 degree z axis turn.

"""

#MQTT Channels:
    # Robot Status channel
        # Moving to random
        # Moving to dap up
        # Grabbing
        # Grabbed
    # Position Channel


"""
1) Robot A – Pick up Block from designated
location
2)Robot A – Move to a position above your
table/conveyor belt (at least 40cm above the
table). Randomize your position by +/- 50 cm X,
+/- 50cm Y, +/-30cm Z. (ex: (+3.5, -3, +7) to your
chosen position
3) Robot A – Send your location to Robot B
4) Robot A – Wait for Robot B to signal it has the
block in the gripper
5) Robot A – Release gripper
6) Robot A – Wait for Robot B to signal your new
position, go there
7) Grab block from Robot B
8) Repeat the process 1-7 three times (3 times!)
9) place Block in the same location as #1
10) Rotate block in the Z axis 90 degrees
"""

"""
1) Robot B – Wait for message from Robot A
2)Robot B – Grab the block from Robot A
3)Robot B – Move to a position above your
table/conveyor belt (at least 40cm above the table).
Randomize your position by +/- 30 cm X, +/- 30cm Y,
+/-30cm Z. (ex: (+3.5, -3, +7) to your chosen position
4) Send your location to Robot A
5) Robot B – Wait for Robot A to signal it has the block
in the gripper
6) Robot B – Release gripper
7) Robot B – Wave bye-bye to the block
8) Repeat the process 1-6 as many times as Robot A
wants to.
"""





"""

import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc, properties=None):
    print("Connected to local broker successfully.")
    client.subscribe("DJ/has_dice")

def on_message(client, userdata, msg):
    print(f"Received local message: {msg.payload.decode()} on topic {msg.topic}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="local_subscriber")
client.on_connect = on_connect
client.on_message = on_message

# Connect to your local broker on the default port 1883
client.connect("localhost", 1883, 60)

client.loop_forever()


"""


# Imports
import sys
sys.path.append('../src')
from robot_controller import robot
from typing import NamedTuple
import time
import FANUCethernetipDriver as EIP
import copy
import time
import paho.mqtt.client as mqtt


# Michel is broker and BILL.
# Charles is DJ

# Broker Address
IP_ADDR = "129.101.132.209"
ROBOTS = {
    "DJ" : '10.1.1.30' ,
    "BILL" : '10.1.1.31'
}
drive_path = ROBOTS['DJ']
HAS_DICE = False
CHANNEL = {
    "DJ_HAS_DICE" : 'DJ/has_dice',
    "DJ_CURRENT_STAGE" : 'DJ/stage',
    "DJ_POSITIONED" : 'DJ/positioned'
}

# Global Positions:
MEETING_PLACE_DJ = [
    335.029,
    717.254,
    309.475,
    84.659,
    -60.902,
    -178.403
]
MEETING_PLACE_BILL = [
    408.599,
    -1078.148,
    327.646,
    93.819,
    -45.958,
    -7.311
]
HOME_POSITION_DJ = [
    633.367,
    -14.117,
    347.720,
    176.624,
    1.579,
    25.557
]
HOME_POSITION_BILL = [
    626.617, # x
    -24.927, # y
    449.008, # z
    177.195,
    -1.215,
    45.038
]


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Successfully connected to the MQTT broker!")
    else:
        print(f"Failed to connect. Reason code: {reason_code}")

def print_cart(cart1):
    print(f"X:{cart1[0]} Y:{cart1[1]} Z:{cart1[2]} W:{cart1[3]} P:{cart1[4]} R:{cart1[5]}")  





def main():
    """! Main program entry"""

    # 1. Create a client instance using the mandatory v2 API specification
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.connect(IP_ADDR, 1883, 60)
    client.loop_start()
    time.sleep(1)

    DJ_crx10 = robot(ROBOTS['DJ'])
    BILL_crx10 = robot(ROBOTS['BILL'])

    # # Set robot speed
    REGULAR_SPEED = 120
    DJ_crx10.set_speed(REGULAR_SPEED)
    BILL_crx10.set_speed(REGULAR_SPEED)

    # # Disable the conveyor belt.
    DJ_crx10.conveyor('stop')
    BILL_crx10.conveyor('stop')

    # Move DJ to home positoon.
    DJ_crx10.write_cartesian_position(HOME_POSITION_DJ)
    BILL_crx10.write_cartesian_position(HOME_POSITION_BILL)


    def dj_handoff_to_bill():
        # Bill close
        BILL_crx10.onRobot_gripper(
            80, # Width
            80, # force
            wait=True
        )
        time.sleep(1)
     
        # dj open
        DJ_crx10.schunk_gripper('open')
        time.sleep(1)
        # finish.
        

    def bill_handoff_to_dj():
        # Dj close
        DJ_crx10.schunk_gripper('close')
        time.sleep(1)

        # bill open
        BILL_crx10.onRobot_gripper(
            150, # Width
            80, # force
            wait=True
        )
        time.sleep(1)
        # finish


    def prepare_meeting_spot(offset_x , offset_y , offset_z):
        new_dj_meeting_spot = copy.deepcopy(MEETING_PLACE_DJ)
        new_bill_meeting_spot = copy.deepcopy(MEETING_PLACE_BILL)

        ####### Apply offsets
        # Apply X
        new_dj_meeting_spot[0] += offset_x
        new_bill_meeting_spot[0] += offset_x

        # apply y
        new_dj_meeting_spot[1] += offset_y
        new_bill_meeting_spot[1] += offset_y

        # apply z
        new_dj_meeting_spot[2] += offset_z
        new_bill_meeting_spot[2] += offset_z

        ###### Deterine the space behind the meeting spot.
        behind_new_meeting_spot = 



    # # Helpers
    # def publish_message(topic : str , message : str):
    #     topic = f"dj/{topic}"
    #     result = client.publish(topic, message, qos=1)
    #     result.wait_for_publish()


    # def on_connect(client, userdata, flags, rc, properties=None):
    #     print("Connected to local broker successfully.")
    #     client.subscribe("test/helloworld")

    # def on_message(client, userdata, msg):
    #     print(f"Received local message: {msg.payload.decode()} on topic {msg.topic}")
        



    # # 5. Send a message
    # # Arguments: topic, payload (your message), qos (Quality of Service)
    # topic = "test/helloworld"
    # message = "Hello, this is a test MQTT message!"

    # result = client.publish(topic, payload=message, qos=1)

    # # Ensure the message was sent before stopping
    # result.wait_for_publish()
    # print(f"Sent: '{message}' to topic: '{topic}'")
    # robot.write_cartesian_position(points)


    # Create new robot object


    # Publish current status
 



    # # End program
    print("==============================")
    print("END OF PROGRAM")
    print("==============================")
    # Drop Connection
    client.loop_stop()
    client.disconnect()

if __name__=="__main__":
    main()
