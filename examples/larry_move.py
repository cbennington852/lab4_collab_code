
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
    "BILL" : '10.1.1.31',
    "LARRY" : "10.1.1.100"
}
drive_path = ROBOTS['LARRY']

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
    REGULAR_SPEED = 50
    crx10.set_speed(REGULAR_SPEED)

    # Disable the conveyor belt.
    # crx10.conveyor('stop')

    curr_pos = crx10.read_current_cartesian_pose()
    curr_pos[2] = curr_pos[2] + 2
    print(curr_pos)

    # Move to pos 1. Figure out later.
    try:
        move_to_cart(
            crx10,
            curr_pos
        )
    except:
        pass

    move_to_cart(
                crx10,
                curr_pos
            )
    
    print(crx10.read_current_cartesian_pose())

    print(crx10.read_current_cartesian_pose())


    # Home Position.
    # HOME_POSITION =[
    #     808, # x
    #     106.000, # y
    #     604.000, # z
    #     -179.015, # w
    #     -1.105, # p
    #     -38.458 # r
    # ]
    # move_to_cart(
    #     crx10,
    #     HOME_POSITION,
    #     verbose=True
    # )



    # move_to_cart(
    #         crx10,
    #         HOME_POSITION[2] + 100,
    #         verbose=True
    #     )
    
    


    # # End program
    print("==============================")
    print("END OF PROGRAM")
    print("==============================")

if __name__=="__main__":
    main()
