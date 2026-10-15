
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
import time

# SETTINGS

MQTT_BROKER_IP = '10.1.1.132'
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
RANDOM_OFFSET = [
    500, # x
    500, # y
    300  # z
]


# NOTE: These are joint positions
CALIBRATION_RESET_POSITION = {
    "DJ" : [0,0,0,0,-90,30],
    "BILL" : [0,0,0,0,-90,0]
}


# Global Positions:
MEETING_PLACE_DJ = [
    335.029 + 300,
    717.254,
    309.475,
    84.659,
    -60.902,
    -178.403 
]
MEETING_PLACE_BILL = [
    408.599 + 300,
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
    100.193,
    -0.669,
    -10.0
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
        630.093,
        -2.269,
        36.637,
        -178.874,
        -1.688,
        -45.867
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

# Need timestamp in message

# MQTT SUBSCRIBER LOGIC

def await_message(channel: str) -> str:
    print(f"Awaiting a Message from channel:  {channel}")
    def on_connect(client, userdata, flags, rc, properties=None):
        client.subscribe(channel)

    output : str | None = None
    def on_message(client, userdata, msg):
        print(f"Received message : {CURRENT_ROBOT} -- {channel} -> [{msg}] {time.time()}")
        nonlocal output
        output = msg.payload.decode()
        

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=MQTT_CLIENT_ID)
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_BROKER_IP, MQTT_PORT, 60)

    client.loop_start()

    # Keep main thread running until condition changes
    try:
        while output == None:
            time.sleep(0.01)
    finally:
        client.loop_stop()
        client.disconnect()
    return output

def await_json_message(channel: str) -> any:
    print(f"Awaiting Message from channel: {channel}")
    return json.decoder.JSONDecoder().decode(await_message(channel))

def await_positioned() -> list[int]:
    json_payload = await_json_message(CHANNEL_OTHER_POSITIONED)
    offset = json_payload['pos']
    print(f"Offset Recevied: {offset}")
    position = [0,0,0]
    position[0] += offset[0] + MEETING_LOCATION[0]
    position[1] += offset[1] + MEETING_LOCATION[1]
    position[2] += offset[2] + MEETING_LOCATION[2]
    print(f"New Meeting Location: [{position}]")
    return position

def await_grabbed():
    return await_message(CHANNEL_OTHER_GRABBED)

def await_released():
    return await_message(CHANNEL_OTHER_RELEASED)

def await_cleared_area():
    print("Waiting for other to clear area")
    return await_message(CHANNEL_OTHER_CLEARED_AREA)

# MQTT PUBLISHER LOGIC



def signal_message(channel : str , message : str = f"""" {{  \'message\' : True , \'time\' : {time.time()}  }} """):
    print(f"Sent message : {CURRENT_ROBOT} -- {channel} -> [{message}]")
    publish.single(
        topic=channel, 
        payload=message, 
        hostname=MQTT_BROKER_IP,
        port=1883
    )

def signal_positioned(offset):
    json_payload = json.dumps({
        "pos" : copy.deepcopy(list(offset[:3])),
        "time" : f"{time.time()}"
    })
    signal_message(CHANNEL_SELF_POSITIONED, json_payload)

def signal_grabbed():
    signal_message(CHANNEL_SELF_GRABBED)

def signal_released():
    signal_message(CHANNEL_SELF_RELEASED)

def signal_cleared_area():
    signal_message(CHANNEL_SELF_CLEARED_AREA)

def recalibrate_robot(crx10):
    cali_pos = CALIBRATION_RESET_POSITION[CURRENT_ROBOT]
    print(cali_pos)
    crx10.write_joint_pose(cali_pos)
    print("Calibration Complete!")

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
            76, # Width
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
    print(START_LOCATION)
    crx10.write_cartesian_position(START_LOCATION)

def position_dice_grab(crx10, position):
    # current_pos = crx10.read_current_cartesian_pose()
    # Realign the y,p,w
    print(f"Incoming Position Argument {position}")
    new_position = copy.deepcopy(MEETING_LOCATION)
    new_position[0] = position[0]
    new_position[1] = position[1]
    new_position[2] = position[2]

    new_safe_position = copy.deepcopy(new_position)

    # This is y
    if CURRENT_ROBOT == 'DJ':
        new_safe_position[1] -= 90
    elif CURRENT_ROBOT == 'BILL':
        new_safe_position[1] += 90
    else:
        raise ValueError("kaboom")

    print(f"new_position {new_position}")
    print(f"new_safe_position: {new_safe_position}")
    crx10.write_cartesian_position(new_safe_position) # align with dice on y and z
    crx10.write_cartesian_position(new_position) # align with dice on x

def grab_dice(crx10, position):
    print(f"""Grabbing Position {position}""")
    position_dice_grab(crx10, position)
    close_grabber(crx10)
    signal_grabbed()

# I want to update fanuc python api.
    # add max cartesian coord points
    # add some other things.
    # Postions named tuples.

def generate_valid_rand_offset():
    """
    Given a random offset range, generates points until one of those points is within the reach of both robots. 
    """
    position_dj = copy.deepcopy(MEETING_PLACE_DJ)
    position_bill = copy.deepcopy(MEETING_PLACE_BILL)
    x_offset = None
    y_offset = None
    z_offset = None

    

    def check_if_in_sphere(pos, maxdist = 1249 - 50):
        return pos[0] ** 2 + pos[1] ** 2 + pos[2] ** 2 < maxdist ** 2

    def generate_rand_pos():
        nonlocal position_dj
        nonlocal position_bill
        nonlocal x_offset
        nonlocal y_offset
        nonlocal z_offset
        position_dj = copy.deepcopy(MEETING_PLACE_DJ)
        position_bill = copy.deepcopy(MEETING_PLACE_BILL)
        x_offset = random.randint(-1 * RANDOM_OFFSET[0] , RANDOM_OFFSET[0]) # x
        y_offset = random.randint(-1 * RANDOM_OFFSET[1] , RANDOM_OFFSET[1]) # y
        z_offset = random.randint(-1 * RANDOM_OFFSET[2] , RANDOM_OFFSET[2]) # z
        position_dj[0] += x_offset
        position_dj[1] += y_offset
        position_dj[2] += z_offset
        position_bill[0] += x_offset
        position_bill[1] += y_offset
        position_bill[2] += z_offset

    # Check to see that both robots can reach the position, and it is valid.
    def position_is_valid(purposed_pos : list[float]) -> bool:
        # if purposed_pos[0] not in range(-1249, 1249):
        #     return False
        # if purposed_pos[1] not in range(-1249 , 1249):
        #     return False
        # if purposed_pos[2] not in range(-1249 , 1249):
        #     return False
        # return True
        return check_if_in_sphere(purposed_pos)

    generate_rand_pos()

    while (position_is_valid(position_dj) == False) or (position_is_valid(position_bill) == False):
        generate_rand_pos()

    # we have valid poses.
    return [
        x_offset,
        y_offset,
        z_offset
    ]



def randomize_position(crx10):
    print("Randomizing position.")
    position = copy.deepcopy(MEETING_LOCATION)
    valid_rand_position = generate_valid_rand_offset()
    # x_offset = random.randint(-1 * RANDOM_OFFSET[0] , RANDOM_OFFSET[0]) # x
    # y_offset = random.randint(-1 * RANDOM_OFFSET[1] , RANDOM_OFFSET[1]) # y
    # z_offset = random.randint(-1 * RANDOM_OFFSET[2] , RANDOM_OFFSET[2]) # z
    position[0] += valid_rand_position[0]
    position[1] += valid_rand_position[1]
    position[2] += valid_rand_position[2]
    print(f"New Meeting Location Offset: {valid_rand_position}")
    print(f"New Meeting Location: [{position}]")
    crx10.write_cartesian_position(position)
    signal_positioned(valid_rand_position)

def clear_area(crx10):
    print("Clearing the area for other robot.")
    current_pos = crx10.read_current_cartesian_pose()

    if CURRENT_ROBOT == 'BILL':
        current_pos[1] += 200
    elif CURRENT_ROBOT == 'DJ':
        current_pos[1] -= 200
    else:
        raise ValueError("Kadoosh")

    crx10.write_cartesian_position(current_pos) # align with dice on x and z
    signal_cleared_area()
    print("Area cleared!")

def give_dice(crx10):
    print(f"Giving Dice to other robot.")
    await_grabbed()
    open_grabber(crx10)



# class CartPosition(NamedTuple):
#     x : float
#     y : float
#     z : float



def do_ending_90_degree_turn(crx10):
    # Above the dice drop off point
    print("Doing an ending 90 degree turn")
    pos = copy.deepcopy(DICE_POSITONS[CURRENT_ROBOT])
    pos[2] += 100
    crx10.write_cartesian_position(pos)
    print("above dice drop point")
 
    # Rotating 90 degrees
    pos[5] += 90
    crx10.write_cartesian_position(pos)
    print("Rotating dice 90 degrees")

    # Back and home
    pos[2] -= 100
    crx10.write_cartesian_position(pos)
    print("going to dice position ")

    open_grabber(crx10)

    pos[2] += 200
    crx10.write_cartesian_position(pos)
    print("Going well above")
    reset_to_home(crx10)
    print("Returning to home")



def do_bye_bye_wave(crx10):
    # go to meeting space.
    print("DJ is waving good bye!")
    for k in range(0 , 3):
        open_grabber(crx10)
        close_grabber(crx10)
    # crx10.write_cartesian_position(MEETING_LOCATION)
    # # Bob up and down!
    # UP_WAVE = copy.deepcopy(MEETING_LOCATION)
    # DOWN_WAVE = copy.deepcopy(MEETING_LOCATION)
    # UP_WAVE[2] += 200
    # DOWN_WAVE[2] -= 200
    # crx10.write_cartesian_position(UP_WAVE)
    # crx10.write_cartesian_position(DOWN_WAVE)


def do_dj_dice_grabs(crx10):
    for _ in range(3):
        print("Awaiting Position...")
        position = await_positioned()
        grab_dice(crx10, position)
        await_cleared_area()
        randomize_position(crx10)
        give_dice(crx10)
        clear_area(crx10)

def do_bill_dice_grabs(crx10):
    for _ in range(3):
        randomize_position(crx10)
        give_dice(crx10)
        clear_area(crx10)
        position = await_positioned()
        grab_dice(crx10, position)
        await_cleared_area()

def grab_dice_at_start(crx10):
    crx10.write_cartesian_position(DICE_POSITONS[CURRENT_ROBOT])
    close_grabber(crx10)
    crx10.write_cartesian_position(START_LOCATION)

def drop_dice_at_start(crx10):
    crx10.write_cartesian_position(START_LOCATION)
    crx10.write_cartesian_position(DICE_POSITONS[CURRENT_ROBOT])
    open_grabber(crx10)

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Successfully connected to the MQTT broker!")
    else:
        print(f"Failed to connect. Reason code: {reason_code}")

# Summary Changes
    # - Added timestamps
    # - Updated Random offset
    # - We could also have a handler funciton to prevent the random coords choosen to be out of coord reach of the robot. 

def main():
    crx10 = robot(ROBOTS[CURRENT_ROBOT])
    time.sleep(1)
    crx10.set_speed(90)
    # Recalibrate robot
    recalibrate_robot(crx10)
    # crx10.write_cartesian_position(MEETING_PLACE_DJ)
    start_time = time.time()
    open_grabber(crx10)
  

    if CURRENT_ROBOT == 'DJ':
        # crx10.write_cartesian_position(MEETING_PLACE_DJ) # To prevent joint limit issues?
        # This might be nessicary to avoid the lock up issue. we can then have it pursue a normal cartesian later.
        # crx10.write_joint_pose([

        # ])
        do_dj_dice_grabs(crx10)
        do_bye_bye_wave(crx10)
        recalibrate_robot(crx10)

    else:
        grab_dice_at_start(crx10)
        do_bill_dice_grabs(crx10)
        # drop_dice_at_start(crx10)
        do_ending_90_degree_turn(crx10)
        recalibrate_robot(crx10)


    end_time = time.time()
    print(f"Total Program Time: {end_time-start_time}")

        


if __name__ == "__main__":
    main()
