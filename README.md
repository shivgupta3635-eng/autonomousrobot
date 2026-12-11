# Smaya Autonomous Robot

This workspace runs a ROS 2 Jazzy robot with an RPLIDAR A1, Arduino motor
driver, RF2O scan odometry, SLAM Toolbox, and Nav2. It also includes keyboard
teleoperation, saved A-to-B routes, and an animated idle face for the HDMI
screen. The camera is not currently used by the navigation stack.

> **Safety:** Test in a clear area at low speed and keep the physical emergency
> stop ready. RF2O uses LiDAR rather than wheel encoders and can drift. LiDAR
> cannot detect every obstacle. Never disable collision monitoring or reduce
> the robot footprint to force a route through.

## 1. Install and build

Install the ROS and Python dependencies once:

```bash
sudo apt update
sudo apt install -y \
  ros-jazzy-rplidar-ros \
  ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup \
  ros-jazzy-slam-toolbox \
  ros-jazzy-rviz2 \
  ros-jazzy-tf2-ros \
  ros-jazzy-nav-msgs \
  ros-jazzy-nav2-msgs \
  ros-jazzy-tf2-geometry-msgs \
  ros-jazzy-eigen3-cmake-module \
  python3-tk \
  python3-serial \
  python3-yaml \
  libboost-dev \
  libeigen3-dev
```

RF2O is in `src/rf2o_laser_odometry`. Build the workspace:

```bash
cd ~/smayaautonomous_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-up-to smayaautonomous
source install/setup.bash
```

### Set up every ROS terminal

Use the same ROS domain and discovery settings **before starting ROS commands
in every terminal**. This configuration keeps this Jetson's local ROS nodes
together and avoids discovery of other machines:

```bash
export ROS_DOMAIN_ID=42
unset ROS_LOCALHOST_ONLY
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
source /opt/ros/jazzy/setup.bash
source ~/smayaautonomous_ws/install/setup.bash
```

Do not change the domain in only one terminal after launching the robot. Nodes
in different domains cannot see each other. Do not start a second hardware or
navigation launch while one is already running.

## 2. Robot face on the screen

The animated eyes and smile run full-screen on the 10-inch HDMI display. Press
**Esc** or **Q** to close the face.

The desktop autostart entry is installed at
`~/.config/autostart/smaya-robot-eyes.desktop`. It runs when the desktop user
logs in. To have it appear immediately after Jetson power-on, enable desktop
auto-login for the `smaya` user.

After a fresh build, install or remove the autostart entry with:

```bash
bash ~/smayaautonomous_ws/src/smayaautonomous/scripts/install_robot_eyes_autostart.sh
bash ~/smayaautonomous_ws/src/smayaautonomous/scripts/install_robot_eyes_autostart.sh --remove
```

To start it manually, use a terminal opened on the Jetson's graphical desktop:

```bash
ros2 run smayaautonomous robot_eyes
```

An SSH terminal without a graphical session has no display. On this Jetson the
active desktop uses `DISPLAY=:1`; do not assume `:0` or force a display value
unless connecting to the active desktop session.

## 3. Keyboard teleoperation

For manual driving, start **only one** hardware launch in terminal 1:

```bash
ros2 launch smayaautonomous robot_hardware.launch.py
```

In terminal 2, with the same ROS environment, start teleoperation:

```bash
ros2 run smayaautonomous teleop
```

Controls:

- **W / Up:** forward
- **S / Down:** reverse
- **A / Left:** pivot left
- **D / Right:** pivot right
- **Space:** stop
- **Q:** quit teleoperation

The teleop node also stops motion after a short key timeout. Quit teleop with
**Q**, then stop the hardware launch with **Ctrl+C**. Do not run teleop at the
same time as Nav2; both can command `/cmd_vel`.

## 4. Create and save a map

Stop any existing hardware or navigation launch first. In terminal 1, start
mapping:

```bash
ros2 launch smayaautonomous mapping.launch.py
```

In terminal 2, start teleop and carefully drive around the area:

```bash
ros2 run smayaautonomous teleop
```

Check that the LiDAR is publishing:

```bash
ros2 topic echo /scan --once
```

While the mapping launch is still running, save the map from terminal 3:

```bash
mkdir -p ~/smayaautonomous_ws/maps
ros2 run nav2_map_server map_saver_cli \
  -f ~/smayaautonomous_ws/maps/robot_map
```

This writes `maps/robot_map.yaml` and `maps/robot_map.pgm`. After saving, quit
teleop with **Q**, then stop the mapping launch with **Ctrl+C**. Do not run
mapping and navigation together; both use the same serial hardware.

## 5. Record an A-to-B route

Start navigation on the saved map in terminal 1:

```bash
ros2 launch smayaautonomous navigation.launch.py \
  map:=$HOME/smayaautonomous_ws/maps/robot_map.yaml \
  use_rviz:=true
```

Wait for localization and navigation to finish starting. In terminal 2, run:

```bash
ros2 run smayaautonomous record_route
```

In RViz, keep the fixed frame set to `map`:

1. Put the robot physically at A.
2. Select **2D Pose Estimate**, click its location on the map, and drag the
   arrow to show its actual heading. This initializes AMCL and records A.
3. Select **Publish Point** and click a reachable B on the map.
4. Confirm the recorder reports that it saved A and B to
   `~/smayaautonomous_ws/maps/route_ab.yaml`.
5. Stop the recorder with **Ctrl+C**.

Do not choose a B behind walls or through a corridor too narrow for the robot.
The map must show a continuous, sufficiently wide path for the configured
footprint.

## 6. Run the saved A-to-B route

Keep the navigation launch running. Make sure the robot is physically at the
saved A, then run in terminal 2:

```bash
ros2 run smayaautonomous navigate_route
```

The route runner publishes saved A as the AMCL initial pose, waits for a
localization estimate near A, and sends B to Nav2. It does not drive the robot
to A. Keep the area clear and supervise the first run.

Check lifecycle state before sending a goal:

```bash
ros2 lifecycle get /map_server
ros2 lifecycle get /amcl
ros2 lifecycle get /planner_server
ros2 lifecycle get /bt_navigator
ros2 action list | grep navigate_to_pose
```

The map server, AMCL, planner, and BT navigator should all report `active [3]`.
If the planner or BT navigator is inactive, do not send the route.

## 7. Start and stop after a reboot

1. Let the Jetson's graphical desktop log in; the robot face starts from desktop
   autostart.
2. Open a terminal, set the ROS environment from section 1, and start exactly
   one `navigation.launch.py` with the saved map.
3. In a second terminal, set the same ROS environment and run the saved route
   only when the robot is at A and the lifecycle checks pass.
4. Stop a route with **Ctrl+C** in its terminal. Stop the stack with **Ctrl+C**
   in the navigation-launch terminal.

For manual driving instead, use the hardware launch and teleop in section 3;
do not run them alongside the navigation launch.

## Troubleshooting

- **Package not found:** source `/opt/ros/jazzy/setup.bash` and
  `~/smayaautonomous_ws/install/setup.bash` in that terminal.
- **Duplicate ROS nodes:** stop old launch terminals with **Ctrl+C**. Start one
  launch only, then check `ros2 node list | sort | uniq -c`. There should be
  only one `/rplidar`, `/rf2o_laser_odometry`, and `/motor_driver`.
- **`map` frame missing / AMCL asks for an initial pose:** use RViz
  **2D Pose Estimate** at the robot's actual position in the map.
- **`navigate_route` says Nav2 rejected the goal:** check that
  `/bt_navigator` is active and that the route command uses the same ROS
  environment as the launch.
- **Planner cannot create a path:** choose a reachable B or improve/remake the
  map. Do not disable collision monitoring or shrink the robot footprint.
- **`no $DISPLAY` when starting the face:** run it from the Jetson's graphical
  desktop. The face autostart runs after desktop login, not in a headless SSH
  shell.

## Tests

```bash
cd ~/smayaautonomous_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
colcon test --packages-select smayaautonomous
colcon test-result --verbose
```
