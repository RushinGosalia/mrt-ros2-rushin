import rclpy
from rclpy.node import Node
from rover_interfaces.srv import SetMode
from std_msgs.msg import String
from std_msgs.msg import Float32
from geometry_msgs.msg import Twist

class ModeServer(Node) :
    def __init__(self): 
            super().__init__('mode_server')
            self.mode = "IDLE"
            self.battery = 100
            self.last_cmd = 0
            self.mode_publisher = self.create_publisher(String, '/mode', 10)
            self.cmd_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
            self.mode_service = self.create_service(SetMode, '/set_mode', self.set_mode)
            self.battery_subscriber = self.create_subscription(Float32, '/battery', self.battery_check, 10)
            self.cmd_subscriber = self.create_subscription(Twist, '/cmd_vel', self.cmd_check, 10)
            self.cmd_timer = self.create_timer(0.05, self.timer_check)


    def cmd_check(self,msg) :
         self.last_cmd = self.get_clock().now()

    def timer_check(self) : 
         if self.mode == "MANUAL" :
              time_elapsed = (self.get_clock().now() - self.last_cmd).nanoseconds
              if time_elapsed > 0.5*1e9 :
               previous_mode = self.mode
               self.mode = "SAFE"
               msg = String()
               msg.data = self.mode
               self.mode_publisher.publish(msg)
               self.get_logger().info(f"Automatic update from {previous_mode} to {self.mode}")
               twist = Twist()
               self.cmd_publisher.publish(twist)               

    def battery_check(self,msg) :
         self.battery = msg.data
         if self.battery < 10 and self.mode != "SAFE":
              previous_mode = self.mode
              self.mode = "SAFE"
              msg = String()
              msg.data = self.mode
              self.mode_publisher.publish(msg)
              self.get_logger().info(f"Automatic update from {previous_mode} to {self.mode}")

    def set_mode(self,request,response) :
         if request.mode == 'SAFE':
              self.change_mode(request.mode,response)
         elif request.mode == 'IDLE' and (self.battery > 15 and self.mode == "SAFE") :
             self.change_mode(request.mode,response)
         elif request.mode == 'MANUAL' and (self.mode == "AUTONOMOUS" or self.mode == "IDLE") :
              self.change_mode(request.mode,response)
              self.last_cmd = self.get_clock().now()
         elif request.mode == 'AUTONOMOUS' and (self.mode == "MANUAL" or self.mode == "IDLE") :
               self.change_mode(request.mode,response)
         else :
             response.success = False
             response.message = f"Mode remains the same {self.mode}"
        
         return response
    
    def change_mode(self,new_mode,response) :
         previous_mode = self.mode
         self.mode = new_mode
         response.success = True
         response.message = f"Mode was updated from {previous_mode} to {self.mode}"
         msg = String()
         msg.data = self.mode
         self.mode_publisher.publish(msg)
         
    
def main(args=None):
    rclpy.init(args=args)

    mode_server = ModeServer()

    rclpy.spin(mode_server)

    mode_server.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()