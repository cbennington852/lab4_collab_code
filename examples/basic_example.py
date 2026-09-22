
# Imports
import sys
sys.path.append('../src')
from robot_controller import robot
from typing import NamedTuple
import time
import FANUCethernetipDriver as EIP
import copy

# class CartPosition(NamedTuple):
#     X: float
#     Y: float
#     Z: float
#     W: float
#     P: float
#     R: float

#     def print(self):
#         print(f"X:{self.X} Y:{self.Y} Z:{self.Z} W:{self.W} P:{self.P} R:{self.R}")


ROBOTS = {
    "DJ" : '10.1.1.30' ,
    "BILL" : '10.1.1.31'
}
drive_path = ROBOTS['BILL']

def print_cart(cart1):
    print(f"X:{cart1[0]} Y:{cart1[1]} Z:{cart1[2]} W:{cart1[3]} P:{cart1[4]} R:{cart1[5]}")


def move_to_cart(
        robot , 
        points ,
        readback_delay_ms = 10 ,
        verbose=False,
        pos_tolerances = [
            1,
            1,
            1,
            1,
            1,
            1,
        ],
    ):
    # Send command
    points_copy = copy.deepcopy(points)
    robot.write_cartesian_position(points)
    # Check if inside bounds.
    # while True:
    #     time.sleep(readback_delay_ms / 1000)
    #     diffs = []
    #     curr_pos = robot.read_current_cartesian_pose()
    #     num_done = 0
    #     print(f"Current Pos {curr_pos}")
    #     for k_here_inc in range(0 , len(points_copy)):
    #         print(f"{k_here_inc} : {points_copy}")
    #         target_pos = points_copy[k_here_inc]
    #         curr = curr_pos[k_here_inc]
    #         print(f"{target_pos} :   {curr} ")
    #         curr_diff = abs(target_pos - curr)
    #         if curr_diff <= pos_tolerances[k_here_inc]:
    #             num_done += 1
    #         diffs.append(curr_diff)
    #     if verbose:
    #         print(f"Current Diffrence in Positions {diffs}")

    #     # Check if within target bounds.
    #     if num_done >= len(curr_pos):
    #         return

  


def main():
    """! Main program entry"""

    # Create new robot object
    crx10 = robot(drive_path)

    # Set robot speed
    REGULAR_SPEED = 120
    crx10.set_speed(REGULAR_SPEED)

    # Disable the conveyor belt.
    crx10.conveyor('stop')

    # Move to pos 1. Figure out later.
    # move_to_cart(
    #     crx10,
    #     [

    #     ]
    # )

    # Home Position.
    HOME_POSITION =[
        808, # x
        106.000, # y
        604.000, # z
        -179.015, # w
        -1.105, # p
        -38.458 # r
    ]
    move_to_cart(
        crx10,
        HOME_POSITION,
        verbose=True
    )

    # Close gripper.
    crx10.onRobot_gripper(
        150, # Width
        80, # force
        wait=True
    )
    time.sleep(1)

    # Above Block
    ABOVE_BLOCK = [
        636.407, # x
        0.671, # y
        151.725, # z
        -179.015, # w
        -1.605, # p
        -41.458 # r
    ]
    move_to_cart(
        crx10,
        ABOVE_BLOCK,
        verbose=True
    )

    # Grabbing
    move_to_cart(
        crx10,
        [
            633.224, # x
            0.533, # y
            33.223, # z
            -179.560, # w
            -0.961, # p
            -41.335 # r
        ],
        verbose=True
    )

    crx10.onRobot_gripper(
            80, # Width
            80, # force
            wait=True
        )
    time.sleep(1)

    # Above Block home
    move_to_cart(
        crx10,
        ABOVE_BLOCK,
        verbose=True
    )


    # Above Conveyor
    ABOVE_CONVEYOR = [
                -159.479, # x
                -1083.676, # y
                390.738, # z
                178.301, # w
                0.072, # p
                -134.643 # r
            ]
    move_to_cart(
        crx10,
        ABOVE_CONVEYOR,
        verbose=True
    )

    # Placing on Conveyor
    move_to_cart(
        crx10,
        [
            -159.479, # x
            -1083.676, # y
            224.738, # z
            178.301, # w
            0.072, # p
            -134.643 # r
        ],
        verbose=True
    )

    # Release
    crx10.onRobot_gripper(
                150, # Width
                80, # force
                wait=True
            )
    time.sleep(1)

    move_to_cart(
        crx10,
        ABOVE_CONVEYOR,
        verbose=True
    )



    # Wait until signal.
    crx10.conveyor('forward')
    prox_signal = 139
    conv_reading = EIP.readDigitalInput(drive_path, prox_signal)
    while conv_reading == 0:
        conv_reading = EIP.readDigitalInput(drive_path, prox_signal)
        time.sleep(0.001)

    # Stop conveyor.
    crx10.conveyor('stop')
    

    # Above pickup.
    crx10.set_speed(45)
    ABOVE_CONVEYOR_PICKUP = [
        -152.562, # x
        -820.665, # y
        326.013, # z
        178.537, # w
        3.518, # p
        -45.854 # r
    ],
    move_to_cart(
        crx10,
        ABOVE_CONVEYOR_PICKUP,
        verbose=True
    )
    crx10.set_speed(REGULAR_SPEED)



    # Pickup Location.
    CONVEYOR_PICKUP = [
        -152.562, # x
        -820.665, # y
        226.013, # z
        178.537, # w
        3.518, # p
        -45.854 # r
    ]
    move_to_cart(
        crx10,
        CONVEYOR_PICKUP,
        verbose=True
    )

    # Grab
    crx10.onRobot_gripper(
        80, # Width
        80, # force
        wait=True
    )
    time.sleep(1)

    # Above pickup.
    move_to_cart(
        crx10,
        ABOVE_CONVEYOR_PICKUP,
        verbose=True
    )

    # Above home dropoff.
    move_to_cart(
        crx10,
        [
            544.612,
            199.427,
            714.592,
            81.694,
            52.848,
            -4.846
        ],
        verbose=True
    )

    #  home dropoff.
    move_to_cart(
        crx10,
        [
            640.149,
            253.120,
            -200.921,
            86.109,
            43.299,
            -3.595
        ],
        verbose=True
    )

    # Release
    crx10.onRobot_gripper(
                150, # Width
                80, # force
                wait=True
            )
    time.sleep(1)

    # Go home
    move_to_cart(
        crx10,
        HOME_POSITION,
        verbose=True
    )
  



    # # End program
    print("==============================")
    print("END OF PROGRAM")
    print("==============================")

if __name__=="__main__":
    main()
