#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    use_sim_time = LaunchConfiguration("use_sim_time")
    namespace = LaunchConfiguration("namespace")
    lidar = LaunchConfiguration("lidar")
    camera = LaunchConfiguration("camera")
    gps = LaunchConfiguration("gps")
    suspension = LaunchConfiguration("suspension")
    xacro_file = LaunchConfiguration("xacro_file")
    xacro_args = LaunchConfiguration("xacro_args")

    default_xacro_file = os.path.join(
        get_package_share_directory("scout_description"), "urdf", "scout_mini.xacro"
    )

    # Run xacro with the options, e.g. "xacro scout_mini.xacro lidar:=true camera:=false gps:=true suspension:=soft"
    robot_description = ParameterValue(
        Command(["xacro ", xacro_file,
                 " lidar:=", lidar, " camera:=", camera, " gps:=", gps,
                 " suspension:=", suspension, " ", xacro_args]),
        value_type=str,
    )

    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        namespace=namespace,
        name="robot_state_publisher",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time, "robot_description": robot_description}],
        remappings=[("/tf", "tf"), ("/tf_static", "tf_static")],
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false",
                              description="Use simulation (Gazebo) clock if true"),
        DeclareLaunchArgument("namespace", default_value="scout_mini", description="Robot namespace"),
        DeclareLaunchArgument("lidar", default_value="true", description="Add the 2D lidar"),
        DeclareLaunchArgument("camera", default_value="true", description="Add the RGB-D camera"),
        DeclareLaunchArgument("gps", default_value="true", description="Add the GPS"),
        DeclareLaunchArgument("suspension", default_value="medium",
                              description="Suspension stiffness: locked, hard, medium or soft"),
        DeclareLaunchArgument("xacro_file", default_value=default_xacro_file,
                              description="Robot xacro file (to use a robot that includes scout_mini.xacro)"),
        DeclareLaunchArgument("xacro_args", default_value="",
                              description='Extra xacro arguments, e.g. "my_arg:=value"'),
        robot_state_publisher_node,
    ])
