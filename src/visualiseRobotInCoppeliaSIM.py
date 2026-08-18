# Description: This script generates the full trajectory (Start -> Test1 -> Test2 -> End)
#              and visualises the robot following it in CoppeliaSim using the joint angles
#              obtained from the inverse kinematics solution.
# Usage: Load robot_kinematic_model_traj.ttt in CoppeliaSim, start the simulation, then run this script.

import time
import numpy as np
from coppeliasim_zmqremoteapi_client import RemoteAPIClient
from trajectories import *

PLOT_PREVIEW = True   # set False to skip the matplotlib preview before connecting to CoppeliaSim
N_LINEAR = 30          # points per linear segment
N_CIRCULAR = 30        # points for the circular segment around the pipe
STEP_DELAY = 0.25      # seconds between simulation steps

print('Program started')

robot = define_robot(d=0.08)
poses = define_robot_poses()

# Generate the full continuous trajectory: Start->Test1 (linear), Test1->Test2 (circular
# around the pipe), Test2->End (linear), with joint continuity preserved across segments.
q = generateFullTrajectory(robot, poses, n_linear=N_LINEAR, n_circular=N_CIRCULAR)
n = q.shape[1]

if PLOT_PREVIEW:
    plotTrajectory3D(q, robot, title="Planned Full Trajectory (Start -> Test1 -> Test2 -> End)")

# connect to the CoppeliaSim server
client = RemoteAPIClient()
sim = client.getObject('sim')

# get the handle of the joint to be controlled
j1_handle = sim.getObject('/Joint1')
j2_handle = sim.getObject('/Joint2')
j3_handle = sim.getObject('/Joint3')
j4_handle = sim.getObject('/Joint4')
j5_handle = sim.getObject('/Joint5')
j6_handle = sim.getObject('/Joint6')

# enable the stepping mode:
sim.setStepping(True)

# start the simulation
sim.startSimulation()

# assign a position to each joint, for each point of the full trajectory
for step in range(n):
     print(f'Step: {step + 1}/{n}')
     sim.setJointPosition(j1_handle, q[0, step])
     sim.setJointPosition(j2_handle, q[1, step])
     sim.setJointPosition(j3_handle, q[2, step])
     sim.setJointPosition(j4_handle, q[3, step])
     sim.setJointPosition(j5_handle, q[4, step])
     sim.setJointPosition(j6_handle, q[5, step])
     sim.step()
     time.sleep(STEP_DELAY)

# stop the simulation
sim.stopSimulation()

print('Program ended')
