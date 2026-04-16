from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    # This is the app_ws move_group launch - planning layer only
    # Hardware interface and controllers are managed by hw_ws
    
    moveit_config = (
        MoveItConfigsBuilder("fairino5_v6_robot", package_name="fairino5_v6_moveit2_config")
        .to_moveit_configs()
    )
    
    use_sim_time = LaunchConfiguration("use_sim_time")

    # MoveIt move_group node (planning layer only).
    # Keep this lean to reduce startup load and runtime jitter.
    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="log",
        parameters=[
            moveit_config.to_dict(),
            {
                # Load only OMPL to reduce CPU/memory overhead.
                "planning_pipelines": ["ompl"],
                "default_planning_pipeline": "ompl",
                # Be less strict about controller timing/state drift on real hardware.
                "trajectory_execution.allowed_execution_duration_scaling": 1.5,
                "trajectory_execution.allowed_goal_duration_margin": 1.5,
                "trajectory_execution.allowed_start_tolerance": 0.05,
            },
            {"use_sim_time": use_sim_time},
        ],
        remappings=[
            # Ensure we subscribe to joint_states published by hw_ws
            ("/joint_states", "/joint_states"),
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        move_group_node,
    ])
