import rclpy
import math
from rclpy.node import Node
from geometry_msgs.msg import Twist
from geometry_msgs.msg import Pose
from std_msgs.msg import String

class WaypointDriver(Node) :
    def __init__(self): 
            super().__init__('waypoint_driver')
            self.odometry = self.create_subscription(Pose, '/rover_pose', self.odom, 10)
            self.publish_cmd = self.create_publisher(Twist, '/cmd_vel', 10)
            self.publish_error = self.create_publisher(String, '/error', 10)
            self.waypoint = 0
            self.start_logged = False

    def odom(self,msg) :
         if self.waypoint == 0 :
             target_x = 2.0
             target_y = 0.0   
         elif self.waypoint == 1 :
             target_x = 2.0
             target_y = 2.0
         elif self.waypoint == 2 :
             target_x = 0.0
             target_y = 2.0                         
         elif self.waypoint == 3 :
             target_x = 0.0
             target_y = 0.0
         else :
              self.stop()
              return

         q = msg.orientation
         v = msg.position
         
         rover_x = v.x
         rover_y = v.y

         if self.start_logged == False :
              self.get_logger().info(f"(Start cords : {rover_x},{rover_y})")
              self.start_logged = True
        
         dx = target_x - rover_x
         dy = target_y - rover_y
         self.distance = math.sqrt(dx**2 + dy**2)   
         rover_yaw = math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z)) 
         target_yaw = math.atan2(dy,dx)
         self.difference_yaw = math.atan2(math.sin(target_yaw - rover_yaw), math.cos(target_yaw - rover_yaw))

         error_msg = String()
         error_msg.data = f"Heading error: {self.difference_yaw:.3f} rad"
         self.publish_error.publish(error_msg)

         if self.distance > 0.2 :
              self.driver()
         else :
              self.get_logger().info(f"Waypoint {self.waypoint} reached")
              self.get_logger().info(f"(Rover cords : {rover_x},{rover_y})")
              self.waypoint += 1

    def driver(self) :
         ang_vel = 1000*self.difference_yaw
         ang_vel = max(-1.0, min(1.0, ang_vel))

         if -0.12 < self.difference_yaw < 0.12 :
              lin_vel = 1000*self.distance
         else :
              lin_vel = 0.0

         lin_vel = max(0.0, min(0.5, lin_vel))

         msg = Twist()
         msg.linear.x = lin_vel
         msg.angular.z = ang_vel
         self.publish_cmd.publish(msg)

    def stop(self) :
         msg = Twist()
         self.publish_cmd.publish(msg)

def main(args=None):
    rclpy.init(args=args)

    waypoint_driver = WaypointDriver()

    rclpy.spin(waypoint_driver)

    waypoint_driver.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()