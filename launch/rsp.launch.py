import os
import subprocess
from pathlib import Path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # This runs in app_ws (application layer) - does NOT include hardware interface
    # Hardware interface runs only in hw_ws (fairino_bringup)
    
    pkg_share = get_package_share_directory("fairino5_v6_moveit2_config")
    urdf_file = os.path.join(pkg_share, "config", "fairino5_v6_robot.urdf.xacro")
    srdf_file = os.path.join(pkg_share, "config", "fairino5_v6_robot.srdf")
    
    # Process xacro to get URDF content
    try:
        robot_description_content = subprocess.check_output(
            ["xacro", urdf_file],
            text=True
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to process xacro file: {e}")
    
    # Read SRDF content
    try:
        with open(srdf_file, 'r') as f:
            robot_description_semantic = f.read()
    except FileNotFoundError as e:
        raise RuntimeError(f"Failed to read SRDF file: {e}")
    
    # Get launch parameters
    use_sim_time = LaunchConfiguration("use_sim_time", default="false")
    
    # Robot State Publisher node
    # This subscribes to /joint_states published by hw_ws's joint_state_broadcaster
    # and publishes TF transforms for visualization
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{
            "robot_description": robot_description_content,
            "robot_description_semantic": robot_description_semantic,
            "use_sim_time": use_sim_time,
        }],
        output="screen",
    )
    
    return LaunchDescription([
        robot_state_publisher_node,
    ])
