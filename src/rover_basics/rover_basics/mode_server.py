import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from rover_interfaces.srv import SetMode

class ModeServer(Node) :
    def __init__(self): 
            super().__init__('mode_server')
            self.mode = "IDLE"
            self.mode_publisher = self.create_publisher(String, '/mode', 10)
            self.mode_service = self.create_service(SetMode, '/set_mode', self.set_mode)

    def set_mode(self,request,response) :
         previous_mode = self.mode
         self.mode = request.mode
         response.success = True
         response.message = f"Mode was updated from {previous_mode} to {self.mode}"
         msg = String()
         msg.data = self.mode
         self.mode_publisher.publish(msg)
         return response

def main(args=None):
    rclpy.init(args=args)

    mode_server = ModeServer()

    rclpy.spin(mode_server)

    mode_server.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()