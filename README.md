# AgileX Product Gazebo Harmonic Simulate
This repository holds packages to simulate AgileX Scout Mini and Bunker robots in ROS2 Jazzy and Gazebo Harmonic.

## Quickstart

### Install and build (common to all robots)

Clone into your workspace and install all dependencies (Gazebo bridge, teleop...):
```bash
cd ~/ros2_ws/src
git clone -b jazzy-harmonic https://github.com/mattiadutto/ugv_gazebo_sim.git
rosdep install --from-paths ugv_gazebo_sim --ignore-src -y
```

Install dependancies and build:
```bash
cd ~/ros2_ws
colcon build
source ~/ros2_ws/install/setup.bash
```

### Launch Scout Mini teleoperation

```bash
# Terminal 1: start the simulation (Gazebo + RViz)
ros2 launch scout_gazebo_sim scout_mini_empty_world.launch.py

# Terminal 2: drive the robot with the keyboard
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/scout_mini/cmd_vel
```

### Launch Bunker teleoperation

```bash
# Terminal 1: start the simulation (Gazebo + RViz)
ros2 launch bunker_gazebo_sim bunker_empty_world.launch.py

# Terminal 2: drive the robot with the keyboard
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/bunker/cmd_vel
```

### Rubicon worlds (rough terrain)

The `agilex_rubicon_worlds` package spawns the robot in the [Rubicon](https://app.gazebosim.org/OpenRobotics/fuel/models/Rubicon) or [Rubicon Snowy](https://app.gazebosim.org/OpenRobotics/fuel/models/Rubicon%20Snowy) world.

```bash
ros2 launch agilex_rubicon_worlds rubicon.launch.py world:=rubicon_snowy
```

- **First launch:** Gazebo downloads the terrain from Gazebo Fuel (~350 MB per world). Gazebo looks frozen during the download: be patient. The terrain is then cached in `~/.gz/fuel`.
- **Options:** `world:=rubicon|rubicon_snowy`, `x_pose`, `y_pose`, `z_pose`, `yaw_pose`, plus the Scout Mini options of the [Advanced settings](#advanced-settings-scout-mini) section.
- **Spawn point:** a flat area in front of the default Gazebo camera. If you change `x_pose`/`y_pose`, also give `z_pose`: the ground is between 0 and 5 m high.
- **Camera:** to center the view on the robot, right-click it in the Entity tree > *Move to*.
- **GPS:** the world is located on the Rubicon Trail (California).
- **Terrain:** steep slopes and big rocks. The Scout Mini is best driven on the gentle areas.

## Advanced settings (Scout Mini)

These launch arguments work with `scout_mini_empty_world.launch.py` and `rubicon.launch.py`:

| Argument | Values | Default | Effect |
|---|---|---|---|
| `lidar` | `true` / `false` | `true` | 2D lidar |
| `camera` | `true` / `false` | `true` | RGB-D camera |
| `gps` | `true` / `false` | `true` | GPS |
| `suspension` | `locked` / `hard` / `medium` / `soft` | `medium` | Stiffness of the wheel suspensions (`locked` = no suspension) |
| `use_rviz` | `true` / `false` | `true` | Start RViz |
| `xacro_file` | path to a `.xacro` | `scout_mini.xacro` | Robot to simulate: another xacro that includes `scout_mini.xacro` (e.g. with a sensor kit on top) |
| `xacro_args` | e.g. `"suspension:=soft"` | empty | Extra xacro arguments |

Example:
```bash
ros2 launch scout_gazebo_sim scout_mini_empty_world.launch.py lidar:=false camera:=false suspension:=soft
```

### Sensors

Topics: `scout_mini/scan`, `scout_mini/rgb_cam/image_raw`, `scout_mini/rgb_cam/depth/image_raw`, `scout_mini/rgb_cam/points`, `scout_mini/rgb_cam/camera_info`, `scout_mini/gps/fix`.

### Suspensions

Each wheel is mounted on an arm that pivots on the chassis around the lateral axis,
with a torsion spring and a damper at the pivot. The wheel can move ±4 cm up and down.

| `suspension` | Sag of each wheel when the robot stands still | Spring stiffness at the pivot |
|---|---|---|
| `locked` | 0 (no suspension: arms fixed to the chassis) | — |
| `hard` | 0.5 cm | 82 N·m/rad |
| `medium` | 1 cm | 41 N·m/rad |
| `soft` | 2 cm | 21 N·m/rad |

- The spring is preloaded so that the robot keeps its nominal height at rest, whatever the preset.
- The damping is computed from the stiffness (damping ratio 0.7) so that the robot does not bounce.
- No official data was found on the real springs: these presets are estimates.
- The arms are part of the chassis mesh: they do not move on screen, but their collisions and the wheels do.
- The angle of each arm is published in `scout_mini/joint_states` (`*_arm_joint`, positive = compression).
- To move the arms by hand without Gazebo (RViz + one slider per joint):
  `ros2 launch scout_tweaking display.launch.py`

## Install the Gazebo software

Gazebo is  a simulator. Gazebo simulates multiple robots in a 3D environment, with extensive dynamic interaction between objects.

[Gazebo Harmonic installation guide](https://gazebosim.org/docs/harmonic/install/).

Download and install gazebo you can go to the website :https://gazebosim.org/docs/harmonic/install/

------

## Current support Gazebo simulation product list

| Product name     | support status |
| :--------------- | -------------- |
| BUNKER           | √              |
| HUNTER 1.0       |                |
| HUNTER 2.0       |                |
| HUNTER SE        |                |
| LIMO             |                |
| RANGER MINI      |                |
| SCOUT 1.0        |                |
| SCOUT 2.0        |                |
| SCOUT MINI       | √              |
| SCOUT MINI(OMNI) |                |
| TRACER           |                |


------
A few notes:
> The idea is to extend this repository to support the Bunker robot in simulation, and later, when I will move to a newer version of ROS2 and Gazebo update for the already supported robot.

> Feel free to write to me or to open a pull request if you want to expand the support. 
