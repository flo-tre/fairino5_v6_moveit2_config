# Fairino5 v6 MoveIt2 Config - Architecture Changes

## Overview

Applied the correct ROS 2 Control architecture for single-robot setup:
- **hw_ws**: Runs hardware interface and controller manager
- **app_ws**: Runs MoveIt planning and visualization only (NO controller manager or hardware)

---

## Files Modified

### 1. **launch/spawn_controllers.launch.py**
**Status**: ❌ **Disabled for app_ws**

**Change**: Removed all controller spawning logic
- **Before**: Used `generate_spawn_controllers_launch()` from MoveIt utilities
- **After**: Returns empty LaunchDescription (controller spawning handled in hw_ws)
- **Reason**: Only hw_ws should spawn controllers

```python
# Now: Returns empty launch - hw_ws (fairino_bringup) handles all controller spawning
return LaunchDescription([])
```

---

### 2. **launch/rsp.launch.py**
**Status**: ✅ **Updated for app_ws**

**Change**: Removed hardware interface, kept only robot state publisher
- **Before**: Included hardware control node setup
- **After**: Only starts robot_state_publisher that subscribes to /joint_states from hw_ws
- **Reason**: Separate hardware layer from application layer

**Key Changes**:
- Removed: `ros2_control_node`, hardware configuration loading
- Added: Custom robot_state_publisher node that:
  - Loads URDF from config files
  - Subscribes to `/joint_states` published by hw_ws
  - Publishes TF transforms for visualization

---

### 3. **launch/move_group.launch.py**
**Status**: ✅ **Updated for app_ws**

**Change**: Removed hardware/controller manager initialization
- **Before**: Used `generate_move_group_launch()` which included controller manager
- **After**: Custom move_group launch that only includes MoveIt planning
- **Reason**: Separate planning from hardware control

**Key Changes**:
- Removed: Hardware interface setup
- Kept: MoveIt move_group node with proper remappings
- Added: Explicit remapping of `/joint_states` to ensure correct topic subscription

---

### 4. **launch/demo.launch.py**
**Status**: ✅ **Updated for app_ws**

**Change**: Completely rebuilt to follow app_ws architecture
- **Before**: Used `generate_demo_launch()` which included everything (hardware, controllers, planning, viz)
- **After**: Custom demo that includes only:
  - RSP (subscribes to joint_states from hw_ws)
  - Move Group (sends commands to hw_ws controller)
  - RViz (visualization)
- **Reason**: app_ws should only have planning and UI layers

**New Structure**:
```
demo.launch.py
├── rsp.launch.py (subscribes to /joint_states from hw_ws)
├── move_group.launch.py (MoveIt planning, connects to hw_ws controller)
└── moveit_rviz.launch.py (visualization)
```

---

### 5. **config/moveit_controllers.yaml**
**Status**: ✅ **Cleaned up**

**Change**: Fixed duplicate entries and added clarifying comments
- **Before**: Had duplicate `action_ns` and `default` fields
- **After**: Cleaned up, added comment about hw_ws connection
- **Reason**: Configuration clarity and to ensure MoveIt connects to hw_ws controller

---

## Data Flow Architecture

### Old (Incorrect) Architecture
```
hw_ws                          app_ws
┌─────────────┐               ┌──────────────┐
│ Controller  │               │  Controller  │ ❌❌❌ DUPLICATE
│ Manager     │               │  Manager     │
└─────────────┘               └──────────────┘
     Conflict!
```

### New (Correct) Architecture
```
hw_ws (Hardware Workspace)     app_ws (Application Workspace)
┌──────────────────────────┐   ┌──────────────────────────┐
│ fairino_bringup/         │   │ fairino5_v6_moveit2_     │
│ real_robot.launch.py     │   │ config/demo.launch.py    │
│                          │   │                          │
│ ✅ controller_manager    │   │ ❌ NO controller_manager │
│ ✅ hardware interface    │   │ ❌ NO hardware           │
│ ✅ joint_state_          │   │ ✅ subscribes to         │
│    broadcaster           │   │    /joint_states ◄───┐  │
│ ✅ fairino5_controller   │   │ ✅ MoveIt move_group│   │
│    (JointTrajectory      │   │ ✅ RViz viz      │   │
│     Action Server)       │   │ ✅ Sends commands│   │
│ Publishes:               │   │    to controller─┘   │
│ • /joint_states ────────────► /joint_states        │
│ • TF transforms         │   │ • Updates scene      │
└──────────────────────────┘   │ • Motion planning    │
                               └──────────────────────┘
```

### Communication Flow

1. **Joint State Flow**:
   - hw_ws: `joint_state_broadcaster` publishes `/joint_states`
   - app_ws: `robot_state_publisher` subscribes and publishes TF
   - MoveIt: Uses `/joint_states` for planning

2. **Command Flow**:
   - MoveIt move_group: Generates trajectory
   - MoveIt: Sends command to `/fairino5_controller/follow_joint_trajectory` (in hw_ws)
   - hw_ws: `fairino5_controller` executes trajectory
   - hw_ws: Updates joint states via `joint_state_broadcaster`

---

## Configuration Files Status

| File | Location | Purpose | Status |
|------|----------|---------|--------|
| ros2_controllers.yaml | config/ | ROS 2 control setup | ✅ OK (used by hw_ws only) |
| moveit_controllers.yaml | config/ | MoveIt controller config | ✅ Updated (cleaned duplicates) |
| fairino5_v6_robot.ros2_control.xacro | config/ | Hardware interface def | ✅ OK (used by hw_ws only) |
| fairino5_v6_robot.srdf | config/ | Semantic robot description | ✅ OK (used by MoveIt) |
| Other configs (kinematics, joint_limits, etc.) | config/ | MoveIt planning configs | ✅ OK |

---

## Testing Checklist

After applying these changes:

- [ ] **Build app_ws**: `cd /work/app_ws && colcon build --packages-select fairino5_v6_moveit2_config`
- [ ] **Build hw_ws**: Ensure hw_ws builds with no errors
- [ ] **Terminal 1 - Start hardware layer**:
  ```bash
  cd /work/hw_ws && source install/setup.bash
  ros2 launch fairino_bringup real_robot.launch.py
  ```
- [ ] **Terminal 2 - Start application layer**:
  ```bash
  cd /work/app_ws && source install/setup.bash
  ros2 launch fairino5_v6_moveit2_config demo.launch.py
  ```
- [ ] **Verify topics**:
  ```bash
  ros2 topic list | grep joint_states
  # Should show: /joint_states
  
  ros2 action list | grep follow
  # Should show: /fairino5_controller/follow_joint_trajectory
  ```
- [ ] **Test MoveIt**: 
  - RViz should show robot
  - Joint states should update in real-time
  - MoveIt should be able to plan and execute trajectories

---

## Benefits of This Architecture

✅ **Single Controller Manager**: Only one instance managing one robot
✅ **Clear Separation**: Hardware layer (hw_ws) vs Application layer (app_ws)  
✅ **Scalability**: Easy to add more robots (add more hw_ws instances)
✅ **Maintainability**: Changes to planning don't affect hardware control
✅ **Robustness**: Hardware failures don't crash planning system
✅ **Testability**: Can test planning without real hardware

---

## Troubleshooting

### Issue: `No controller found` error
- **Cause**: hw_ws not running controller manager
- **Fix**: Start hw_ws fairino_bringup first

### Issue: `/joint_states` not publishing
- **Cause**: hw_ws controller manager not started
- **Fix**: Ensure hw_ws ros2_control_node is running

### Issue: MoveIt can't execute trajectories
- **Cause**: MoveIt can't find action server
- **Fix**: Verify `fairino5_controller` is spawned in hw_ws

### Issue: RViz shows wrong joint states
- **Cause**: RSP subscribing to wrong topic
- **Fix**: Verify `/joint_states` topic exists and is published

---

## References

- hw_ws: `/work/hw_ws/src/frcobot_ros2-3.0.0_RobotV3.8.6/fairino_bringup/launch/real_robot.launch.py`
- app_ws: `/work/app_ws/src/fairino5_v6_moveit2_config/launch/`
- ROS 2 Control Docs: https://control.ros.org/
- MoveIt 2 Docs: https://moveit.ros.org/
