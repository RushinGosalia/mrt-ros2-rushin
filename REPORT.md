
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

# Task 3 C1

### My Basic Understanding
**1. Calling thread :** The thread currently executing your code.  
**2. Synchronous call:** A service call that waits for its response before returning.  
**3. Deadlock :** 2 operations waiting for each other to get completed waiting in an infinite loop.  
**4. Asynchronous call :** A service call that initiates a request and returns without waiting for the response  
**5. Future :** An object representing a result that hasn't necessarily arrived yet.
6. ReentrantCallbackGroup : Multiple callbacks belonging to this group are allowed to execute simultaneously.
7. MutuallyExclusiveCallbackGroup : Only one callback belonging to this group can execute at a time. (default)

### Debug
1. Ran both the node
2. Called self_check, set_mode to 'Manual", set_mode to 'Autonomous'
3. self_check is working properly
4. Manual worked well so set_mode is also working properly
5. Thus I concluded that the problem arises when self.check_client.call() runs
6. The callback is waiting for the response, while the response is waiting to be processed by the executor.
7. Simillar to Polling in STM
8. self.check_client.call() essentially blocks the thread and thus it cannot process the response
9. This creates a deadlock

### Code fix
1. You can run rclpy.spin() in a seperate thread which processes the incoming responses while thread 1 of the main program while set_mode is still running.  
This solves the deadlock problem and still uses synchronou call
2. But the tutorial says avoid using synchronous calls whnv possible
3. So we use Asynchronous calls
4. Thus adding async await future (refer to code) will solve the problem of the executor waiting
5. Now the executor is free to execute other callbacks while it waits for a future
6. But ros2 has MutuallyExclusiveCallbackGroup so 2 callbacks cannot run together within the same group
7. Thus when it awaits for future even though the executor is free the /set_mode callback is paused but still active and waiting to change the mode while /self_check response is ready but is blocked by group restriction
8. So we create a new client group
9. Now /set_mode callback can wait to change meanwhile, the executor can process the /self_check response handling because it belongs to a different callback group

### Summary
1. Executor being free and the callback group being available are two different things.  
- The executor is free to schedule work.  
- But the callback group refuses to let the client's response handling execute because /set_mode still occupies that group
2. async/await future : Solves the executor being blocked due to synchronous calls
3. ReentrantCallbackGroup : Solves the same MutuallyExclusiveCallbackGroup restriction problem

---
---

# Task 3 C2

### Failures and learnings
1. ALOTTTTTTT of time debugging the 0.5 sec /cmd_vel condition
2. Finally remembered the concept of Hal_get_Tick() and implemented the same thing
2. Forgot to add a conditon to reject when anything else except the 4 modes is requested
3. Learnt how to create a subscriber and use that info

### Flowchart
![C2 Flowchart](media/c2_flowchart.jpeg)

### Test Results

| Test | What I Observed | Result |
|---|---|---|
| T1 | Mode changed to MANUAL | Pass |
| T2 | Mode did not change from MANUAL to IDLE | Pass |
| T3 | Mode did not change to FLY | Pass |
| T4 | Mode switched to SAFE after stopping `/cmd_vel` | Pass |
| T5 | Mode stayed AUTONOMOUS for 5 seconds | Pass |
| T6 | Mode switched to SAFE when battery was 8% | Pass |
| T7 | Mode remained SAFE when battery was 12% and IDLE was requested | Pass |
| T8 | Mode changed to IDLE when battery was 50% | Pass |
| T9 | Mode remained SAFE when MANUAL was requested | Pass |
### Test 1
Pass : Mode changed to Manual
![C2 Test 1](media/c2_t1.png)
### Test 2
Pass : Mode did Not Change from Manual to Idle back
![C2 Test 2](media/c2_t2.png)
### Test 3
Pass : Mode did Not Change to Fly
![C2 Test 3](media/c2_t3.png)
### Test 4
Pass : Manual to Safe Instantly when I pressed Ctrl + C
![C2 Test 4](media/c2_t4.png)
### Test 5
Pass : It Stays Autonomous
![C2 Test 5](media/c2_t5.png)
### Test 6
Pass : Switched Instantly to Safe when Battery = 8
![C2 Test 6](media/c2_t6.png)
### Test 7
Pass : Mode Remains Safe
![C2 Test 7](media/c2_t7.png)
### Test 8
Pass : Mode changes to Idle
![C2 Test 8](media/c2_t8.png)
### Test 9
Pass : Mode Remains Safe and doesnt change to Manual
![C2 Test 9](media/c2_t9.png)

---
---

# Task 3 C3

### My Basic Understanding
1. Everything was normal to implement
2. Until BEST_EFFORTS showed 0 missing messages
3. Turns out
4. Publisher --> ROS Middleware --> Mechanism for communication --> Subscriber
5. Now the Mechanism for communication matters
6. lo : it is a loopback interface when we communicate over local host
7. So that loss 10% commands drops 10% os messages which travel through lo
8. Mechanisms for communication
- UDP Transport : Fast DDS sends messages using UDP which travel through lo and looses 10%
- Shared Memory Transport : Fast DDS makes the data available to a shared memory accessible to both pub and sub, It doesnt need to travel through lo
9. Default Setting is Through shared memory and thats why its showing 0 missing messages for BEST_EFFORT
10. Theres still an error that the subscribers starts reading the messages late thats why the First number received is not 1 (Idk how to solve that)

### Table expected (after debugging)
| QoS         | Messages sent | Messages missing |
|-------------|--------------:|-----------------:|
| RELIABLE    |          3000 |                0 |
| BEST_EFFORT |          3000 |              300 |
### Table I got
| QoS         | Messages sent | Messages missing |
|-------------|--------------:|-----------------:|
| RELIABLE    |          3001 |                0 |
| BEST_EFFORT |          3000 |              283 |
### RELIABLE
![C3 Test 8](media/c3_t1.png)
### BEST_EFFORT
![C3 Test 8](media/c3_t2.png)
### BEST_EFFORT to RELIABLE
This is because a Reliable sub demands a Reliable guarantee pub which it cannot provide cause it is Best Effort
![C3 Test 8](media/c3_t3.png)

---
---

# TASK 3 C4

### Bug 1 : QoS Compatibility
**1. Symptomps :**
- "Incompatibility QoS warning"
- Error received on compatibility as soon as I launch

**2. Commands :**
- Inspected QoS Setting by running
- ros2 topic info /battery --verbose

**3. Cause :**
- Publisher on /battery is set as BEST_EFFORT
- Subscriber on /battery is set as Default = RELIABLE
- This is not compatible because (mentioned in C3)

**4. Fix :**
- Changed battery_sensor publisher on /battery Relaibility profile to Reliable

### Bug 2 : Simulating time by use_sim_time on /clock
**1. Symptomps :**
- Checked node list, topic list, node and topic info
- Checked echo on battery and health_status
- battery was working properly but health status wasnt getting any input
- But it did have one publisher
- So somehow health_monitor node was listed as a publisher but wasnt publishing

**2. Commands :**
- ros2 node list
- ros2 topic list
- ros2 node info
- ros2 topic info
- ros2 topic echo /battery
- ros2 topic echo /health_status
- ros2 node info /health_monitor
- ros2 param get /health_monitor use_sim_time

**3. Cause :**
- When i did topic list saw an extra topic /clock
- health_monitor had also subscribed to that topic
- Then i ran param get and use_sim_time was TRUE
- So it used Simulated time based on the topic /clock
- But there was no publisher on /clock thus it wasnt advancing
- /clock wasnt advancing hense the timer created to publish wasnt initiating the callback
- Hense no Publish on health_status

**4. Fix :**
- Saw the launch file
- Removed a line of code which set health-monitor to use_sim_time
- parameters=[{'use_sim_time': True}],
- This made health_monitor not use_sim_time and use system time as all the other nodes and topics

### Bug 3 : Mismatch of namespace : /rover
**1. Symptomps :**
- Ran node list
- Instead of /speed_limiter it was /rover/speed_limiter
- Then did topic lists, node info etc etc
- Every topic which speed_limiter pub or sub had /rover infront of it

**2. Commands :**
- Same as Bug 2 
- Only change the topic and node names in /topic and /node

**3. Cause :**
- The topics it subscribed to had /rover in front of it
- The actual intended topics where the info was published didnt have that
- health status was posted on /health_staus while spee limited subscribed to /rover/health_status
- These 2 are different topics
- So /rover was causing the mismatch

**4. Fix :**
- Had to find out what is adding /rover
- Nothin in the speed_limiter.py file
- In the launch file there was a line added
- namespace='rover',
- Deleted this line
- Everything is working now

### All Bugs Found and Fixed
![C4 Test 1](media/c4_t1.png)

---
---

# Task 3 C5

### My Basic Understanding and Report
**1. Pose :** position + orientation
- Positioin gives (x,y,z)
- Orientation gives Quaternions (qx,qy,qz,qw)
- We use the quaternions to calculate the Yaw 

**2. Yaw :** Angle made w x-axis

**3. Quaternions :** I tried to read about them and understand the formulas derivation for Yaw but i couldnt understand and there was a deadline so ill do that later

### How the rover works

**1. How to Calculate errors :**
- We calculate the rover cords and the waypoint cords
- Use distance formula to calc the distance
- We calculate the Rover Yaw
- We calcilate the Yaw of the line joining Rover and Waypoint
- We calculate error = difference of yaws
- When difference = 0 that means rover points towards the waypoint which we want

**2. How to Steer :** 
- Now we have the errors in distance and yaw
- Give lin_vel proportional to distance
- Give ang_vel proportional to yaw error
- Update the waypoint when distance < 0.2
- Now it aims for the next waypoint

**3. How to handle when waypoint behind rover :**
- Instad of giving lin_vel prop to distance
- We give it only if the yaw error is from -pi/2 to pi/2 (in code its -0.12,0.12 to make it look mopre accurate like a Square)
- Thus only give velocity if the rover has to turn an acute angle to point the waypoint
- Otherwise 0 lin_vel and only angular velocity
- If i did not add this then it would take a longer circular turn than just rotate in one place

### Odometry Problems 
1. Like Harshit bhaiya mentioned odom calculates the predicted cords
2. So we cannot use that cause it is not accurate and the path is wayyyy off
3. Instead I created a new topic rover_pose on gz side
4. Its publishes the publish_model_pose
5. Bridged rover_pose to Ros2 in YAML config
6. And used that instead of odom
7. Because rover_pose directly read the actual gazebo world coordinates and not the predicted ones

### Simulation Video
[Watch the rover driving demonstration](https://drive.google.com/file/d/1S8YuA_FRe0oRuiq3M1l4_kWg85ZejI-r/view?usp=sharing)
![C5 Test 1](media/c5_t1.png)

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

**5. Task 3 C2 :**
- Launch Node  
ros2 run rover_brains c2_mode_server
- Request Service  
ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: 'MANUAL'}"
- Update /battery  
ros2 topic pub --once /battery std_msgs/msg/Float32 "{data: 50.0}"
- Continuously Update /cmd_vel  
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"

**6. Task 3 C3 :**  
- For Fast DDS --> UDP Transport  
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4  
echo $FASTDDS_BUILTIN_TRANSPORTS

**6. Debug :**  
- Nodes
  - ros2 node list
  - ros2 node info /node
  - ros2 node list --include-hidden-nodes
  - ros2 run <package_name> <node_name>
  - ros2 pkg executables rover_basics (checks executable packages)
- Topics
  - ros2 topic list
  - ros2 topic list -t (message type)
  - ros2 topic echo /topic
  - ros2 topic info /topic
  - ros2 topic info /topic --verbose (QoS Profile)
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
  - ros2 service type /service (find type)
  - ros2 service info /service
  - ros2 interface list (msgs and services)
  - ros2 service call <service_name> <service_type> <arguments>

**7. Terminator :**  
- Open : Ctrl + Alt + T
- Copy/Paste : Ctrl + Shift + C/V
- Split Vertically : Ctrl + Shift + E
- Split Horizontally : Ctrl + Shift + O
- Close Terminal : Ctrl + Shift + W
- Maximise/Minimise : Ctrl + Shift + X
- Next Terminal : Ctrl + Tab
