
# Task 1

### My Basic Understanding
**1. Package.xml :** Declares package dependencies  
**2. Setup.py :** Python package installation configuration for ament_python pkg  
**3. CMakeLists.txt :** ament_cmake pkg installation configuration  

### Media
![Task 1 rqt_graph](media/task1_rqt.png)
![Task 1 rqt_graph - Alternate](media/task1_rqt_alternate.png)

---
---
# Task 2

### My Basic Understanding
**1. rover.urdf.xacro :** Xacro version of rover  
**2. rover.urdf :** Extended description of Xacro file  
**3. bridge.yaml :** File mapping topic names and msg types of ros2 to gazebo or vice verca  
**4. world.sdf :** Basic empty world with additional boulders  
**5. bringup.launch.py :** Launches all required components together  
**6. robot_state_publisher :** ROS's understanding and visualization of the robot  
**7. DiffDrive Plugin :** Reads from cmd_vel and simulates movement of wheels  
**8. Odometry :** Rover's position, orientation, linear/angular velocities  
  
**9. Important Nodes and Topics :**
   - **robot_state_publisher :** ROS's understanding and visualization of the robot and publishes them on /tf or /tf_static. Helps visualization on Rviz
   - **/tf or /tf_static :** Fixed coordinate transform
   - **teleop_twist_keyboard :** Keybord inputs publishes on /cmd_vel
   - **/cmd_vel :** Linear and angular vel cmds
   - **/odom :** Rover's estimated position, orientation and velocity
   - **/clock :** Simulation time
   - **ros_gz_bridge :** Subscribes to ros2 topics, converts the message type, Publishes to gz topics (or vice verca) essentially acting as a bridge

### How It's All Connected

**1. Following a Keypress :**  
[Node: teleop_twist_keyboard] --> (ros2 topic: /cmd_vel, type: geometry_msgs/msg/Twist) --> [Node: ros_gz_bridge] --> (gz topic: /cmd_vel, type: gz.msgs.Twist) --> [Gazebo: Diff Drive Plugin] --> wheels spin

**2. Diff Drive Plugin :**  
It Actually moves the wheels.  
It subscribes to /cmd_vel to listen to linear/angular velocities in the msg type of gz.msgs.Twist.  
Its Publishes on gz topic /odom to publish the rovers current odometry.  
We added this Plugin in rover.urdf.xacro which includes All 4 joints, Wheel radius and seperation, Topics.

**3. Bridge Configuration : Yaml File Format(Respectively)**  
ros_topic_name: "/cmd_vel", "/odom", "/clock"  
gz_topic_name: "/cmd_vel", "/odom", "/clock"  
ros_type_name: "geometry_msgs/msg/Twist", "nav_msgs/msg/Odometry", "rosgraph_msgs/msg/Clock"  
gz_type_name: "gz.msgs.Twist", "gz.msgs.Odometry", "gz.msgs.Clock"  
direction: ROS_TO_GZ, GZ_TO_ROS, GZ_TO_ROS  

**4. Robot State Publisher :**  
It takes robot describption from the urdf file and publishes its Coordinate Transformations on /tf (Dynamic) and /tf_static (Stationary).  
It calculates where each links should be relative to each other using these transformations.  
Rviz uses this to visualise the rover, without it it would visualise or the links but the connections between them would be improper or inaccurate

**5. Clock :**  
Gazebo has a seperate simulation clock.  
We need to bridge the sim clock because ros2 uses computer time while gz uses its own sim time.  
/clock and the parametere set use_sim_time = truee tells ros2 to use gz clock to maintain proper sync and timestamps

### Simulation Video
[Watch the rover driving demonstration](https://drive.google.com/file/d/1jI7UocG5AUUtkt-eDDJBzDwVMVb33ekk/view?usp=sharing)
### Media
![ROS 2 Topics](media/ros2_topics.png)
![Gazebo Topics](media/gz_topics.png)
![Task 2 RQT Graph](media/task2_rqt.png)
![Task 2 RQT Graph - Alternate](media/task2_rqt_alternate.png)

---
---

# Important Commands

**1. Workspace Setup :**  
cd ~/rover_ws  
source /opt/ros/jazzy/setup.bash  
source install/setup.bash  

**2. Build Workspace :**  
cd ~/rover_ws
colcon build --symlink-install

**3. Task 1 :**  
- ros2 launch rover_basics bringup.launch.py
- ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: 'MANUAL'}"
- rqt_graph

**4. Task 2 Launch :**  
- Simulation  
ros2 launch rover_gazebo bringup.launch.py
- Rviz  
ros2 launch urdf_tutorial display.launch.py model:=$HOME/rover_ws/src/rover_description/rover.urdf.xacro
- Keyboard  
ros2 run teleop_twist_keyboard teleop_twist_keyboard

**5. Debug :**  
- Nodes
  - ros2 node list
  - ros2 node info /node
  - ros2 node list --include-hidden-nodes
- Topics
  - ros2 topic list
  - ros2 topic list -t (message type)
  - ros2 topic echo /topic
  - ros2 topic info /topic
  - ros2 topic hz /cmd_vel (frequency)
  - ros2 topic type /topic
- Gazebo
  - gz topic -l 
  - gz topic -i -t /topic (info)
  - gz topic -e -t /topic (echo)
- Parameteres
  - ros2 param list /node
  - ros2 param get /node param
  - ros2 param set /node param value
- Services
  - ros2 service list
  - ros2 service type /service
  - ros2 service info /service
  - ros2 interface list (msgs and services)
 
