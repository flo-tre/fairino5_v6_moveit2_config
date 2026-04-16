import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # App workspace demo - runs ONLY MoveIt planning + visualization
    # NO controller manager or hardware interface (those run in hw_ws only)
    
    use_sim_time = LaunchConfiguration("use_sim_time", default="false")
    use_gui = LaunchConfiguration("use_gui", default="true")
    
    # Get package share directory
    pkg_share = FindPackageShare("fairino5_v6_moveit2_config")
    rsp_launch = PathJoinSubstitution([pkg_share, "launch", "rsp.launch.py"])
    move_group_launch = PathJoinSubstitution([pkg_share, "launch", "move_group.launch.py"])
    rviz_launch = PathJoinSubstitution([pkg_share, "launch", "moveit_rviz.launch.py"])
    
    # Include RSP (Robot State Publisher - subscribes to /joint_states from hw_ws)
    rsp_launch_description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(rsp_launch),
        launch_arguments={"use_sim_time": use_sim_time}.items(),
    )
    
    # Include Move Group (MoveIt motion planning - connects to hw_ws controller)
    move_group_launch_description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(move_group_launch),
        launch_arguments={"use_sim_time": use_sim_time}.items(),
    )
    
    # Include RViz (Visualization)
    rviz_launch_description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(rviz_launch),
        launch_arguments={"use_gui": use_gui}.items(),
    )
    
    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        DeclareLaunchArgument("use_gui", default_value="true"),
        rsp_launch_description,
        move_group_launch_description,
        rviz_launch_description,
    ])
