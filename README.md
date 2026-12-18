# AgileX robots in Gazebo Harmonic

This repository contains packages to simulate the AgileX Scout Mini and Bunker robots with ROS 2 Jazzy and Gazebo Harmonic.

![Scout Mini in the Rubicon Snowy world, in Gazebo Harmonic](doc/Gazebo_Agilex_Scout_Mini_Rubicon_Snowy.png)

## Quickstart

### Install and build (common to all robots)

Clone the repository into your workspace and install all its dependencies (Gazebo bridge, teleop...):
```bash
cd ~/ros2_ws/src
git clone -b jazzy-harmonic https://github.com/ymollard/ugv_gazebo_sim.git
rosdep install --from-paths ugv_gazebo_sim --ignore-src -y
```

Build the workspace:
```bash
cd ~/ros2_ws
colcon build
source ~/ros2_ws/install/setup.bash
```

### Scout Mini teleoperation

```bash
# Terminal 1: start the simulation (Gazebo + RViz)
ros2 launch scout_gazebo_sim scout_mini_empty_world.launch.py

# Terminal 2: drive the robot with the keyboard
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/scout_mini/cmd_vel
```

### Bunker teleoperation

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

- **First launch:** Gazebo downloads the terrain from Gazebo Fuel (~350 MB per world). Gazebo looks frozen during the download, so be patient. The terrain is then cached in `~/.gz/fuel`. Each world has its own terrain, which is downloaded separately.
- **Options:** `world:=rubicon|rubicon_snowy`, `x_pose`, `y_pose`, `z_pose`, `yaw_pose`, plus the Scout Mini options listed in the [Advanced settings](#advanced-settings-scout-mini) section.
- **Spawn point:** a flat area in front of the default Gazebo camera. If you change `x_pose` or `y_pose`, also set `z_pose`: the ground height varies between 0 and 5 m.
- **Camera:** to center the view on the robot, right-click it in the Entity tree and select *Move to*.
- **GPS:** the world is located on the Rubicon Trail (California).
- **Terrain:** steep slopes and large rocks. The Scout Mini is best driven on the gentler areas.

## Advanced settings (Scout Mini)

These launch arguments work with both `scout_mini_empty_world.launch.py` and `rubicon.launch.py`:

| Argument | Values | Default | Effect |
|---|---|---|---|
| `lidar` | `true` / `false` | `true` | 2D lidar |
| `camera` | `true` / `false` | `true` | RGB-D camera |
| `gps` | `true` / `false` | `true` | GPS |
| `suspension` | `locked` / `hard` / `medium` / `soft` | `medium` | Stiffness of the wheel suspensions (`locked` = no suspension) |
| `use_rviz` | `true` / `false` | `true` | Start RViz |
| `xacro_file` | path to a `.xacro` | `scout_mini.xacro` | Robot to simulate: another xacro file that includes `scout_mini.xacro` (e.g. with a payload on top) |
| `xacro_args` | any | empty | Extra xacro arguments |

Example:
```bash
ros2 launch scout_gazebo_sim scout_mini_empty_world.launch.py lidar:=false camera:=false suspension:=hard
```

### Sensors

Topics: 
- `scout_mini/scan`
- `scout_mini/rgb_cam/image_raw`
- `scout_mini/rgb_cam/depth/image_raw`
- `scout_mini/rgb_cam/points`
- `scout_mini/rgb_cam/camera_info`
- `scout_mini/gps/fix`

### Suspensions

Each wheel is mounted on an arm that pivots on the chassis around the lateral axis,
with a torsion spring and a damper at the pivot. Each wheel can move up and down by ±4 cm.

| `suspension` | Sag of each wheel when the robot stands still | Spring stiffness at the pivot |
|---|---|---|
| `locked` | 0 (no suspension: the arms are fixed to the chassis) | — |
| `hard` | 0.5 cm | 82 N·m/rad |
| `medium` | 1 cm | 41 N·m/rad |
| `soft` | 2 cm | 21 N·m/rad |

- The springs are preloaded so that the robot keeps its nominal height at rest, whatever the preset.
- The damping is computed from the stiffness (damping ratio of 0.7) so that the robot does not bounce.
- No official data was found on the real springs: these presets are estimates.
- The arms are part of the chassis mesh: they do not move on screen, but their collisions and the wheels do.
- The angle of each arm is published on `scout_mini/joint_states` (`*_arm_joint`, positive = compression).
- To move the arms by hand without Gazebo (RViz + one slider per joint):
  `ros2 launch scout_tweaking display.launch.py`

------

## Supported products

Although files in these packages exist for Bunker too, they are designed for Scout Mini. Refer to [upstream](https://github.com/mattiadutto/ugv_gazebo_sim.git) for more robots.
