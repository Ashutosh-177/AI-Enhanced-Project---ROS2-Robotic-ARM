# Robotic Arm Trajectory Simulation

Author: Ashutosh (ashutosh691067@gmail.com)

This project contains Python scripts and resources for simulating and visualizing trajectories for a 6-DOF robotic arm using CoppeliaSim. The project focuses on controlling a robotic arm equipped with a parallel jaw gripper, ensuring it follows a predefined path consisting of straight-line and circular segments around a copper pipe.

## Overview

The primary objective of this project is to generate valid and safe trajectories for a 6-DOF robotic arm. The robot is tasked with moving from an initial pose to a target pose while avoiding collisions and respecting joint limits. The project leverages Python scripts for trajectory generation and visualization within the CoppeliaSim environment.

## Achievements

### The following tasks were accomplished in this project:

1. **Robot Kinematic Model Definition**:
   - Defined a 6-DOF robotic arm model with accurate joint limits and kinematic chain using the `roboticstoolbox` and `spatialmath` libraries.

2. **Pose Definition**:
   - Specified start, end, and test poses in the task space, as well as the center point for circular trajectories.

3. **Trajectory Generation**:
   - Developed functions to generate linear and circular trajectories for the robotic arm:
     - **Linear Trajectory**: A straight-line path between two poses in the task space.
     - **Circular Trajectory**: A circular path defined by a start pose, an end pose, and a center point.

4. **Inverse Kinematics with Joint Limits**:
   - Implemented an inverse kinematics function that respects joint limits, ensuring valid joint angles for each point in the generated trajectory.

5. **Simulation in CoppeliaSim**:
   - Integrated the generated trajectories with the CoppeliaSim environment to visualize the robotic arm's motion following the calculated paths.

6. **Collision Avoidance**:
   - Ensured that the generated trajectories allow the robotic arm to move safely without colliding with the environment, particularly the copper pipe.

## Repository Structure

The repository is organized as follows:

```
|-- src
|   |-- robot_kinematic_model_traj.ttt
|   |-- trajectories.py
|   |-- visualiseRobotInCoppeliaSIM.py
|   |-- figure_geometry_gripper.png
|   |-- figure_end_effector_frame_task.png
|   |-- requirements.txt
|-- commands.txt
|-- README.md
```

### Key Files

- **`robot_kinematic_model_traj.ttt`**: CoppeliaSim scene file containing the robot model and simulation environment.
- **`trajectories.py`**: Contains functions for generating linear and circular trajectories for the robot.
- **`visualiseRobotInCoppeliaSIM.py`**: Script for visualizing the robot’s trajectory in CoppeliaSim.
- **`figure_geometry_gripper.png`**: An image illustrating the geometry of the robotic gripper.
- **`figure_end_effector_frame_task.png`**: An image depicting the end-effector frame and task layout.
- **`requirements.txt`**: A file listing the required Python packages for running the scripts.

### Robot Structure and Task Layout

The 6-DOF robotic arm used in this project is illustrated in the images below. The arm is equipped with a parallel jaw gripper and is designed to follow complex trajectories in a 3D space while avoiding collisions with its environment.

#### Gripper Geometry

<img src="./src/figure_geometry_gripper.png" alt="Gripper Geometry" width="600" height="400">

#### End Effector Frame and Task Layout
<img src="./src/figure_end_effector_frame_task.png" alt="End Effector Frame and Task Layout" width="600" height="400">


## Installation

1. **Enter the Project Directory**:
   ```bash
   cd robotic-arm-trajectory-simulation/src
   ```

2. **Install Required Python Libraries**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install CoppeliaSim**:
   - Download and install from [CoppeliaSim’s official website](https://www.coppeliarobotics.com/).
   - Load the `robot_kinematic_model_traj.ttt` scene file.

## Usage

1. **Generate Trajectories**:
   - The `trajectories.py` script contains functions for generating both linear and circular trajectories for the robot. These functions are utilized in the `visualiseRobotInCoppeliaSIM.py` script to create and visualize the robot's motion.

2. **Visualize in CoppeliaSim**:
   - Open CoppeliaSim and load the `robot_kinematic_model_traj.ttt` scene.
   - Run the `visualiseRobotInCoppeliaSIM.py` script to generate the trajectory using the functions from `trajectories.py` and visualize the robot following this trajectory:
     ```bash
     python visualiseRobotInCoppeliaSIM.py
     ```
   - The robot should now follow the prescribed path in the simulation environment.

## AI-Assisted Improvements: Prompt Cards

This project is part of an **AI Modified Project** assignment. The original trajectory code was improved by giving prompts to **Claude** (Anthropic). Each card below records one improvement: the problem, the prompt used, the files that changed and the result.

| # | Card | Area | Files |
|---|------|------|-------|
| 1 | [Remove ±2π joint-angle jumps](#card-1--remove-2π-joint-angle-jumps) | Bug fix | `trajectories.py` |
| 2 | [Keep IK on one solution branch](#card-2--keep-ik-on-one-solution-branch) | Motion quality | `trajectories.py` |
| 3 | [Join the segments into one trajectory](#card-3--join-the-segments-into-one-trajectory) | Feature | `trajectories.py` |
| 4 | [3D trajectory preview plot](#card-4--3d-trajectory-preview-plot) | Visualization | `trajectories.py` |
| 5 | [Rewrite the CoppeliaSim runner](#card-5--rewrite-the-coppeliasim-runner) | Usability | `visualiseRobotInCoppeliaSIM.py` |
| 6 | [Stop NaN in the circular arc](#card-6--stop-nan-in-the-circular-arc) | Robustness | `trajectories.py` |
| 7 | [Step-by-step run commands](#card-7--step-by-step-run-commands) | Documentation | `commands.txt`, `README.md` |

---

### Card 1 — Remove ±2π joint-angle jumps

**Problem:** In CoppeliaSim, some joints suddenly spun a full turn between two points, even though the Cartesian path was smooth.

**Prompt:**
> When I run the trajectory in CoppeliaSim, some joints sometimes spin almost 360° between two points next to each other, even though the end-effector path is smooth. I think `ikine_LM` is returning the same angle as θ on one point and θ ± 2π on the next. Add a helper in `trajectories.py` that unwraps the joint angles along the time axis so these jumps disappear, then clips them back to the robot's joint limits. Use it on the output of both the linear and the circular trajectory functions. Keep the output shape as `(6, n)`.

**Changes:** Added `_unwrap_and_clip()`, which runs `np.unwrap(q, axis=1)` and then `np.clip` against `robot.qlim`. `generateLinearTrajectory` and `generateCircularTrajectory` now return their output through this helper.

**Result:** No more full-turn jumps. Each joint now moves smoothly and stays within its limits.

---

### Card 2 — Keep IK on one solution branch

**Problem:** Where one segment ended and the next began, the arm could flip between elbow-up and elbow-down, because each segment started its IK from a new guess.

**Prompt:**
> The linear and circular trajectory functions each start their inverse kinematics from zeros, so where one segment ends and the next begins, the arm can jump to a different IK solution (elbow up vs elbow down). Add an optional `q0_init` argument to `generateLinearTrajectory` and `generateCircularTrajectory`. Use it as the IK starting guess for the first point, and use the previous point's solution for every point after that. Document the new argument in the docstrings, and don't break existing calls.

**Changes:** Both generators accept `q0_init: np.ndarray = None`. The first point starts from `q0_init`, and each later point starts from the previous point's joint solution.

**Result:** Each segment starts from where the last one ended, so the arm no longer flips configuration at the joins.

---

### Card 3 — Join the segments into one trajectory

**Problem:** The three segments of the task (linear, circular around the pipe, linear) were generated separately, so the full path had to be joined by hand.

**Prompt:**
> Write a `generateFullTrajectory(robot, poses, n_linear=30, n_circular=30)` function in `trajectories.py` that builds the whole task as one joint-space trajectory: StartPose → TestPose1 (linear), TestPose1 → TestPose2 (circular around CenterPointC, so the gripper goes around the copper pipe), TestPose2 → EndPose (linear). Start each segment from the last joint configuration of the one before it (using `q0_init`), stack the three segments, and run the unwrap/clip step on the combined result. Return a `(6, N)` array and add a NumPy-style docstring.

**Changes:** Added `generateFullTrajectory()`, which chains the three generators through `q0_init`, stacks them with `np.hstack`, and runs `_unwrap_and_clip` on the result.

**Result:** One function call now returns the whole Start → Test1 → Test2 → End motion, with no jumps at the joins.

---

### Card 4 — 3D trajectory preview plot

**Problem:** The only way to check a planned path was to run it in CoppeliaSim.

**Prompt:**
> Add a `plotTrajectory3D(q, robot, title)` function that runs forward kinematics on every column of a `(6, n)` joint trajectory and plots the 3D end-effector path with matplotlib. Mark the start point in green and the end point in red, label the axes in metres, add a legend, and return the `(n, 3)` array of positions so it can be checked in code too. I want to check the path quickly before starting CoppeliaSim.

**Changes:** Added `plotTrajectory3D()`, which calls `robot.fkine` at each step and draws a 3D line plot with start and end markers.

**Result:** The planned path can be checked before running the simulation. `trajectory_preview.png` is an example of the plot.

---

### Card 5 — Rewrite the CoppeliaSim runner

**Problem:** The visualisation script ran only one segment, and its settings were hard-coded in the loop.

**Prompt:**
> Update `visualiseRobotInCoppeliaSIM.py` so it uses `generateFullTrajectory` and plays the full Start → Test1 → Test2 → End motion instead of one segment. Move the settings to named constants at the top of the file (`PLOT_PREVIEW`, `N_LINEAR`, `N_CIRCULAR`, `STEP_DELAY`). If `PLOT_PREVIEW` is true, show the 3D preview before connecting to CoppeliaSim. Use stepping mode, start and stop the simulation from the script, and print progress as `Step: k/N`. Update the header comment to describe the new behaviour.

**Changes:** The script now builds the full trajectory, can show the preview plot, reads its settings from constants, and starts and stops the simulation itself in stepping mode.

**Result:** One command plays the whole task in CoppeliaSim. Point counts and speed can be changed without editing the logic.

---

### Card 6 — Stop NaN in the circular arc

**Problem:** Floating-point rounding could push the cosine of the arc angle slightly outside [-1, 1], so `np.arccos` returned `NaN`.

**Prompt:**
> In `generateCircularTrajectory`, the angle between CA and CB is computed with `np.arccos(dot / (|CA||CB|))`. Floating-point error can push this value slightly outside [-1, 1] and produce NaN. Make this calculation safe without changing what the function does.

**Changes:** The cosine is now clipped to the range `[-1.0, 1.0]` before `np.arccos` is called.

**Result:** The arc angle is always a valid number, even when the points are nearly lined up.

---

### Card 7 — Step-by-step run commands

**Problem:** It was not clear how to launch CoppeliaSim with the scene and run the script on Windows.

**Prompt:**
> Write the exact Windows (PowerShell) commands to run this project from start to finish: install the requirements, open CoppeliaSim Edu with `robot_kinematic_model_traj.ttt` already loaded, and run `visualiseRobotInCoppeliaSIM.py` from a second terminal. Say whether I need to press Play myself. Save the steps in `commands.txt`, then add a section to the README listing the improvements made with these prompts.

**Changes:** Added `commands.txt` with the install, launch and run steps, and added this Prompt Cards section to the README.

**Result:** The project can be set up and run by following the steps in order.

---

### How these prompts were written

- **Name the exact function or file** (`generateCircularTrajectory`, `visualiseRobotInCoppeliaSIM.py`) so the change stays small and in the right place.
- **Describe what you see and what you think causes it** (for example, "joints spin 360°… I think `ikine_LM` returns θ ± 2π"), so the AI can check your guess.
- **List what must stay the same**: output shape `(6, n)`, joint limits, existing calls still working.
- **Ask for docstrings and clear settings** so the result is easy to read and grade.
