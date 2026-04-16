from launch import LaunchDescription


def generate_launch_description():
    # NOTE: Controller spawning is handled in hw_ws (fairino_bringup)
    # app_ws only runs MoveIt planning and subscribes to joint_states from hw_ws
    # No controller manager or spawner needed here
    return LaunchDescription([])
