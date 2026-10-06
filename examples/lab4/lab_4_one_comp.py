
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
import json
sys.path.append('../src')
from robot_controller import robot
from typing import NamedTuple
import time
import FANUCethernetipDriver as EIP
import copy
import paho.mqtt.client as mqtt
import paho.mqtt.publish as publish
import random

# SETTINGS

MQTT_BROKER_IP = '129.101.132.209'
MQTT_PORT = 1883
CURRENT_ROBOT = 'DJ'

ROBOTS = {
    "BILL" : '10.1.1.31',
    "DJ" : '10.1.1.30'
}

OTHER_ROBOT = 'DJ' if CURRENT_ROBOT == 'BILL' else 'BILL'
CURRENT_IP = ROBOTS[CURRENT_ROBOT]
MQTT_CLIENT_ID = CURRENT_ROBOT

# POSITIONS
START_LOCATION = [0, 0, 0, 0, 0, 0] # cart position
MEETING_LOCATION = [0, 0, 0, 0, 0, 0] # cart position
SAFE_LOCATION = copy.deepcopy(MEETING_LOCATION) # cart position
RANDOM_OFFSET = [500, 500, 300]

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
# HOME_POSITIONS = {
#     "DJ"
# }
HOME_POSITION_DJ = [
    594.185,
    -32.643,
    491.753,
    179.193,
    -0.669,
    -147.212
]
HOME_POSITION_BILL = [
    626.617, # x
    -24.927, # y
    449.008, # z
    177.195,
    -1.215,
    45.038
]

DICE_POSITONS = {
    "BILL": [
        369.888,
        -9.095,
        38.852,
        -178.661,
        1.334,
        -47.820
    ],
    "DJ" : None
}


if CURRENT_ROBOT == 'BILL':
    START_LOCATION = copy.deepcopy(HOME_POSITION_BILL)
    MEETING_LOCATION = copy.deepcopy(MEETING_PLACE_BILL)
    SAFE_LOCATION = copy.deepcopy(MEETING_LOCATION) # cart position
    SAFE_LOCATION[1] += 90.0
elif CURRENT_ROBOT == 'DJ':
    START_LOCATION = copy.deepcopy(HOME_POSITION_DJ)
    MEETING_LOCATION = copy.deepcopy(MEETING_PLACE_DJ)
    SAFE_LOCATION = copy.deepcopy(MEETING_LOCATION) # cart position
    SAFE_LOCATION[1] -= 90.0
else:
    raise ValueError(f"Invalid robot selected, must be in {ROBOTS}")


# CHANNELS
CHANNEL_SELF_POSITIONED = f'{CURRENT_ROBOT}/positioned'
CHANNEL_SELF_RELEASED = f'{CURRENT_ROBOT}/released'
CHANNEL_SELF_GRABBED = f'{CURRENT_ROBOT}/grabbed'
CHANNEL_SELF_CLEARED_AREA = f'{CURRENT_ROBOT}/cleared_area'

CHANNEL_OTHER_POSITIONED = f'{OTHER_ROBOT}/positioned'
CHANNEL_OTHER_RELEASED = f'{OTHER_ROBOT}/released'
CHANNEL_OTHER_GRABBED = f'{OTHER_ROBOT}/grabbed'
CHANNEL_OTHER_CLEARED_AREA = f'{OTHER_ROBOT}/cleared_area'

# MQTT SUBSCRIBER LOGIC

def await_message(channel: str) -> str:
    def on_connect(client, userdata, flags, rc, properties=None):
        client.subscribe(channel)

    output: str
    def on_message(client, userdata, msg):
        print(f"Received message : {CURRENT_ROBOT} -- {channel} -> [{msg}]")
        nonlocal output
        output = msg.payload.decode()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=MQTT_CLIENT_ID)
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_BROKER_IP, MQTT_PORT, 60)

    client.loop_forever()
    return output

def await_json_message(channel: str) -> any:
    return json.decoder.JSONDecoder().decode(await_json_message(channel))

def await_positioned() -> list[int]:
    offset = await_json_message(CHANNEL_OTHER_POSITIONED)
    position = [a + b for a, b in zip(offset, MEETING_LOCATION[:3])]
    return position

def await_grabbed():
    return await_message(CHANNEL_OTHER_GRABBED)

def await_released():
    return await_message(CHANNEL_OTHER_RELEASED)

def await_cleared_area():
    return await_message(CHANNEL_OTHER_CLEARED_AREA)

# MQTT PUBLISHER LOGIC

def signal_message(channel : str , message : str = "True"):
    print(f"Sent message : {CURRENT_ROBOT} -- {channel} -> [{message}]")
    publish.single(
        topic=channel, 
        payload=message, 
        hostname=MQTT_BROKER_IP,
        port=1883
    )

def signal_positioned(offset):
    signal_message(CHANNEL_SELF_RELEASED, json.dumps(list(offset[:3])))

def signal_grabbed():
    signal_message(CHANNEL_SELF_GRABBED)

def signal_released():
    signal_message(CHANNEL_SELF_RELEASED)

def signal_cleared_area():
    signal_message(CHANNEL_SELF_CLEARED_AREA)

# DICE PASSING LOGIC

def open_grabber(crx10):
    if CURRENT_ROBOT == "BILL":
        # Ensure Gripper open
        crx10.onRobot_gripper(
            150, # Width
            80, # force
            wait=True
        )
        time.sleep(1)
    elif CURRENT_ROBOT == "DJ":
        # Ensure Gripper open
        crx10.schunk_gripper('open')
        time.sleep(1)
    else:
        raise ValueError("Exploded")

def close_grabber(crx10):
    if CURRENT_ROBOT == "BILL":
        # Ensure Gripper close
        crx10.onRobot_gripper(
            80, # Width
            80, # force
            wait=True
        )
        time.sleep(1)
    elif CURRENT_ROBOT == "DJ":
        # Ensure Gripper close
        crx10.schunk_gripper('close')
        time.sleep(1)
    else:
        raise ValueError("Exploded")
    
def reset_to_home(crx10):
    crx10.write_cartesian_position(START_LOCATION)


def goto_start(crx10):
    open_grabber(crx10)
    print("Going to home")
    crx10.write_cartesian_position(START_LOCATION)

def position_dice_grab(crx10, position):
    current_pos = crx10.read_cartesian_pose()
    align_pos = list(position)
    align_pos[0] = current_pos[0] # Keep same X position to avoid hitting dice sideways
    crx10.write_cartesian_position(align_pos) # align with dice on y and z
    crx10.write_cartesian_position(position) # align with dice on x

def grab_dice(crx10, position):
    position_dice_grab(crx10, position)
    close_grabber(crx10)
    signal_grabbed()
    await_released()

def randomize_position(crx10):
    offset = [a * (1.0 - random.random()*2) for a in RANDOM_OFFSET[:3]]
    position = [a + offset for a in MEETING_LOCATION[:3]]
    crx10.write_cartesian_position(position)
    signal_positioned(offset)

def clear_area(crx10):
    current_pos = crx10.read_cartesian_pose()
    align_pos = list(SAFE_LOCATION)
    align_pos[0] = current_pos[0] # Keep same X position to avoid hitting dice sideways
    crx10.write_cartesian_position(align_pos) # align with dice on y and z
    signal_cleared_area()

def give_dice(crx10):
    await_grabbed()
    open_grabber(crx10)

def do_dj_dice_grabs(crx10):
    for _ in range(3):
        position = await_positioned()
        grab_dice(crx10, position)
        await_cleared_area()
        randomize_position(crx10)
        give_dice(crx10)
        clear_area()

def do_bill_dice_grabs(crx10):
    for _ in range(3):
        randomize_position(crx10)
        give_dice(crx10)
        clear_area()
        position = await_positioned()
        grab_dice(crx10, position)
        await_cleared_area()

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Successfully connected to the MQTT broker!")
    else:
        print(f"Failed to connect. Reason code: {reason_code}")

def print_cart(cart1):
    print(f"X:{cart1[0]} Y:{cart1[1]} Z:{cart1[2]} W:{cart1[3]} P:{cart1[4]} R:{cart1[5]}")  

def main():
    crx10 = robot(ROBOTS[CURRENT_ROBOT])
    time.sleep(1)
    crx10.set_speed(40)
    goto_start(crx10)

    
    # if (CURRENT_ROBOT == 'BILL'):
    #     grab_dice_at_start()

    # do_dice_grabs()

    # if (CURRENT_ROBOT == 'BILL'):
    #     drop_dice_at_start()
    # else: reset_to_home()


if __name__ == "__main__":
    main()
# def main():
#     """! Main program entry"""

#     # 1. Create a client instance using the mandatory v2 API specification
#     client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
#     client.on_connect = on_connect
#     client.connect(IP_ADDR, 1883, 60)
#     client.loop_start()
#     time.sleep(1)

#     DJ_crx10 = robot(ROBOTS['DJ'])
#     BILL_crx10 = robot(ROBOTS['BILL'])

#     # # Set robot speed
#     REGULAR_SPEED = 120
#     DJ_crx10.set_speed(REGULAR_SPEED)
#     BILL_crx10.set_speed(REGULAR_SPEED)

#     # # Disable the conveyor belt.
#     DJ_crx10.conveyor('stop')
#     BILL_crx10.conveyor('stop')

#     # Move DJ to home positoon.
#     DJ_crx10.write_cartesian_position(HOME_POSITION_DJ)
#     BILL_crx10.write_cartesian_position(HOME_POSITION_BILL)


#     def dj_handoff_to_bill():
#         # Bill close
#         BILL_crx10.onRobot_gripper(
#             80, # Width
#             80, # force
#             wait=True
#         )
#         time.sleep(1)
     
#         # dj open
#         DJ_crx10.schunk_gripper('open')
#         time.sleep(1)
#         # finish.
        

#     def bill_handoff_to_dj():
#         # Dj close
#         DJ_crx10.schunk_gripper('close')
#         time.sleep(1)

#         # bill open
#         BILL_crx10.onRobot_gripper(
#             150, # Width
#             80, # force
#             wait=True
#         )
#         time.sleep(1)
#         # finish


#     class MeetingDetails(NamedTuple):
#         new_dj_meeting_spot : list[float]
#         new_bill_meeting_spot : list[float]
#         behind_new_dj_meeting_spot : list[float]
#         behind_new_bill_meeting_spot : list[float]


#     def prepare_meeting_spot(offset_x , offset_y , offset_z) -> MeetingDetails:
#         new_dj_meeting_spot = copy.deepcopy(MEETING_PLACE_DJ)
#         new_bill_meeting_spot = copy.deepcopy(MEETING_PLACE_BILL)

#         ####### Apply offsets
#         # Apply X
#         new_dj_meeting_spot[0] += offset_x
#         new_bill_meeting_spot[0] += offset_x

#         # apply y
#         new_dj_meeting_spot[1] += offset_y
#         new_bill_meeting_spot[1] += offset_y

#         # apply z
#         new_dj_meeting_spot[2] += offset_z
#         new_bill_meeting_spot[2] += offset_z

#         ###### Deterine the space behind the meeting spot.
#         behind_new_dj_meeting_spot = copy.deepcopy(new_dj_meeting_spot)
#         behind_new_bill_meeting_spot = copy.deepcopy(new_bill_meeting_spot)

#         # Whatever "behind means"
#         BEHIND_OFFSET = 30
#         behind_new_bill_meeting_spot[1] += BEHIND_OFFSET # add 30 to y.
#         behind_new_dj_meeting_spot[1] -= BEHIND_OFFSET # subtrasct 30 from y

#         return MeetingDetails(
#             new_dj_meeting_spot=new_dj_meeting_spot,
#             new_bill_meeting_spot=new_bill_meeting_spot,
#             behind_new_dj_meeting_spot=behind_new_dj_meeting_spot,
#             behind_new_bill_meeting_spot=behind_new_bill_meeting_spot
#         )

#     def move_to_meeting(meeting_details : MeetingDetails):
#             # Move behind meeting spots
#             DJ_crx10.write_cartesian_position(HOME_POSITION_DJ)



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
 
