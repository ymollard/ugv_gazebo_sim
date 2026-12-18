#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory, get_package_prefix
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.conditions import IfCondition


def generate_launch_description():
    # Specify the name of the package
    pkg_name = "scout_gazebo_sim"
    namespace = "scout_mini"

    launch_file_dir = os.path.join(get_package_share_directory(pkg_name), "launch")
    pkg_gazebo_ros = get_package_share_directory("ros_gz_sim")

    # Arguments and parameters
    use_rviz = LaunchConfiguration("use_rviz", default="true")
    rviz_config_file = LaunchConfiguration(
        "rviz_config_file", default="scout_mini.rviz"
    )
    use_sim_time = LaunchConfiguration("use_sim_time", default="true")
    x_pose = LaunchConfiguration("x_pose", default="0.0")
    y_pose = LaunchConfiguration("y_pose", default="0.0")
    yaw_pose = LaunchConfiguration("yaw_pose", default="3.14")
    world_name = LaunchConfiguration("world_name", default="empty.world")

    declare_world_name_arg = DeclareLaunchArgument(
        "world_name", default_value=world_name, description="Specify Gazebo world name"
    )

    declare_user_rviz_arg = DeclareLaunchArgument(
        "use_rviz", default_value=use_rviz, description="Run rviz if true"
    )

    declare_rviz_config_file_arg = DeclareLaunchArgument(
        "rviz_config_file",
        default_value=rviz_config_file,
        description="Rviz configuration file",
    )

    # Set GAZEBO environment variables
    install_dir = get_package_prefix("scout_description")

    if "GZ_SIM_RESOURCE_PATH" in os.environ:
        os.environ["GZ_SIM_RESOURCE_PATH"] = (
            os.environ["GZ_SIM_RESOURCE_PATH"] + ":" + install_dir + "/share/"
        )
    else:
        os.environ["GZ_SIM_RESOURCE_PATH"] = install_dir + "/share/"

    os.environ["GZ_SIM_SYSTEM_PLUGIN_PATH"] = ":".join(
        [
            os.environ.get("GZ_SIM_SYSTEM_PLUGIN_PATH", default=""),
            os.environ.get("LD_LIBRARY_PATH", default=""),
        ]
    )

    world = PathJoinSubstitution(
        [get_package_share_directory(pkg_name), "worlds", world_name]
    )

    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={
            "gz_args": ["-v 4 -r ", world],
            "on_exit_shutdown": "true",
        }.items(),
    )

    # Rviz config file
    rviz_config_path = PathJoinSubstitution(
        [get_package_share_directory("scout_description"), "rviz", rviz_config_file]
    )

    # Nodes
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        namespace=namespace,
        name="rviz2",
        arguments=["-d", rviz_config_path],
        condition=IfCondition(use_rviz),
        remappings=[
            ("/goal_pose", "goal_pose"),
            ("/clicked_point", "clicked_point"),
            ("/initialpose", "initialpose"),
            ("/move_base_simple/goal", "move_base_simple/goal"),
            ("/tf", "tf"),
            ("/tf_static", "tf_static"),
        ],
    )

    robot_state_publisher_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, "scout_mini_robot_state_publisher.launch.py")
        ),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "namespace": namespace,
            "lidar": LaunchConfiguration("lidar"),
            "camera": LaunchConfiguration("camera"),
            "gps": LaunchConfiguration("gps"),
            "suspension": LaunchConfiguration("suspension"),
            "xacro_file": LaunchConfiguration("xacro_file"),
            "xacro_args": LaunchConfiguration("xacro_args"),
        }.items(),
    )

    robot_spawn_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, "spawn_scout_mini.launch.py")
        ),
        launch_arguments={
            "namespace": namespace,
            "x_pose": x_pose,
            "y_pose": y_pose,
            "yaw_pose": yaw_pose,
        }.items(),
    )

    # Ros Bridge Gazebo
    namespaced_bridge_file = os.path.join(
        get_package_share_directory(pkg_name),
        "config",
        "scout_mini_bridge_ros_gz.yaml",
    )

    ros_gz_bridge_node = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=["--ros-args", "-p", f"config_file:={namespaced_bridge_file}"],
    )

    ld = LaunchDescription()

    # Declare the launch options
    ld.add_action(declare_world_name_arg)
    ld.add_action(declare_user_rviz_arg)
    ld.add_action(declare_rviz_config_file_arg)
    ld.add_action(DeclareLaunchArgument("lidar", default_value="true", description="Add the 2D lidar"))
    ld.add_action(DeclareLaunchArgument("camera", default_value="true", description="Add the RGB-D camera"))
    ld.add_action(DeclareLaunchArgument("gps", default_value="true", description="Add the GPS"))
    ld.add_action(DeclareLaunchArgument("suspension", default_value="medium",
                                        description="Suspension stiffness: locked, hard, medium or soft"))
    ld.add_action(DeclareLaunchArgument(
        "xacro_file",
        default_value=os.path.join(get_package_share_directory("scout_description"), "urdf", "scout_mini.xacro"),
        description="Robot xacro file (to use a robot that includes scout_mini.xacro)"))
    ld.add_action(DeclareLaunchArgument("xacro_args", default_value="",
                                        description='Extra xacro arguments, e.g. "my_arg:=value"'))

    # Add the commands to the launch description
    ld.add_action(gzserver_cmd)
    ld.add_action(robot_state_publisher_cmd)
    ld.add_action(robot_spawn_cmd)
    ld.add_action(ros_gz_bridge_node)

    ld.add_action(rviz_node)

    return ld
