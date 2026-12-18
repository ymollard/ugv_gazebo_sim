#!/usr/bin/env python3
# Spawn an AgileX robot in a Rubicon world.

import os

from ament_index_python.packages import get_package_share_directory, get_package_prefix
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

# Default spawn: flat area in front of the default Gazebo camera, ground at z = 3.69 m
DEFAULT_X = "-2.5"
DEFAULT_Y = "-0.75"
DEFAULT_YAW = "1.57"
GROUND_Z = 3.69
SAFETY_MARGIN_Z = 0.05  # spawn 5 cm above the ground

ROBOTS = {
    "scout_mini": {
        "description_pkg": "scout_description",
        "sim_pkg": "scout_gazebo_sim",
        "base_height": 0.18,  # height of base_link above flat ground (wheel axle 0.10 + radius 0.08)
        "bridge_file": "scout_mini_bridge_ros_gz.yaml",
        "rviz_file": "scout_mini.rviz",
    },
    "bunker": {
        "description_pkg": "bunker_description",
        "sim_pkg": "bunker_gazebo_sim",
        "base_height": 0.35,
        "bridge_file": "bunker_bridge_ros_gz.yaml",
        "rviz_file": "bunker.rviz",
    },
}


def launch_setup(context):
    robot = context.launch_configurations["robot"]
    world = context.launch_configurations["world"]
    x = context.launch_configurations["x_pose"]
    y = context.launch_configurations["y_pose"]
    z = context.launch_configurations["z_pose"]
    yaw = context.launch_configurations["yaw_pose"]
    use_rviz = context.launch_configurations["use_rviz"]

    config = ROBOTS[robot]
    sim_share = get_package_share_directory(config["sim_pkg"])
    description_share = get_package_share_directory(config["description_pkg"])

    if z == "":
        z = str(GROUND_Z + config["base_height"] + SAFETY_MARGIN_Z)

    # Let Gazebo find the robot meshes (package://... URIs)
    install_dir = get_package_prefix(config["description_pkg"])
    os.environ["GZ_SIM_RESOURCE_PATH"] = (
        os.environ.get("GZ_SIM_RESOURCE_PATH", "") + ":" + install_dir + "/share/"
    )

    world_file = os.path.join(
        get_package_share_directory("agilex_rubicon_worlds"), "worlds", world + ".sdf"
    )
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("ros_gz_sim"), "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": "-r " + world_file, "on_exit_shutdown": "true"}.items(),
    )

    rsp_arguments = {
        "use_sim_time": "true",
        "namespace": robot,
        "lidar": context.launch_configurations["lidar"],
        "camera": context.launch_configurations["camera"],
        "gps": context.launch_configurations["gps"],
        "suspension": context.launch_configurations["suspension"],
        "xacro_args": context.launch_configurations["xacro_args"],
    }
    # Empty xacro_file = default xacro of the robot
    if context.launch_configurations["xacro_file"] != "":
        rsp_arguments["xacro_file"] = context.launch_configurations["xacro_file"]

    robot_state_publisher = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(sim_share, "launch", robot + "_robot_state_publisher.launch.py")
        ),
        launch_arguments=rsp_arguments.items(),
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-topic", robot + "/robot_description",
            "-name", robot,
            "-x", x, "-y", y, "-z", z, "-Y", yaw,
        ],
        output="screen",
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{"config_file": os.path.join(sim_share, "config", config["bridge_file"])}],
    )

    actions = [gazebo, robot_state_publisher, spawn, bridge]

    if use_rviz == "true":
        actions.append(
            Node(
                package="rviz2",
                executable="rviz2",
                namespace=robot,
                arguments=["-d", os.path.join(description_share, "rviz", config["rviz_file"])],
                parameters=[{"use_sim_time": True}],
                remappings=[("/tf", "tf"), ("/tf_static", "tf_static")],
            )
        )

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("robot", default_value="scout_mini",
                              choices=["scout_mini", "bunker"], description="Robot to spawn"),
        DeclareLaunchArgument("world", default_value="rubicon",
                              choices=["rubicon", "rubicon_snowy"], description="World to load"),
        DeclareLaunchArgument("x_pose", default_value=DEFAULT_X, description="Spawn x position"),
        DeclareLaunchArgument("y_pose", default_value=DEFAULT_Y, description="Spawn y position"),
        DeclareLaunchArgument("z_pose", default_value="",
                              description="Spawn z position (empty = automatic for the default spawn point)"),
        DeclareLaunchArgument("yaw_pose", default_value=DEFAULT_YAW, description="Spawn yaw angle"),
        DeclareLaunchArgument("use_rviz", default_value="true", description="Start RViz"),
        DeclareLaunchArgument("lidar", default_value="true", description="Add the 2D lidar"),
        DeclareLaunchArgument("camera", default_value="true", description="Add the RGB-D camera"),
        DeclareLaunchArgument("gps", default_value="true", description="Add the GPS"),
        DeclareLaunchArgument("suspension", default_value="medium",
                              description="Scout Mini suspension stiffness: locked, hard, medium or soft"),
        DeclareLaunchArgument("xacro_file", default_value="",
                              description="Scout Mini xacro file (empty = scout_mini.xacro)"),
        DeclareLaunchArgument("xacro_args", default_value="",
                              description='Extra xacro arguments, e.g. "my_arg:=value"'),
        OpaqueFunction(function=launch_setup),
    ])
