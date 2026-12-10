import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

class BatteryNode(Node):
# Both BatteryNode and Node are classes,
# BatteryNode is smtg we created rn and Node is something we inherited from rclpy
# self.declare_parameter/self.create_timer/self.create_publisher are methods frome Node class
# self.battery_level/self.publish_timer are attributes
# battery_level stores a variable while publish_timer stores an object (timer object)
    def __init__(self): 
        super().__init__('battery_node')
        self.battery_level = 100.0
        self.publisher = self.create_publisher(Float32,'/battery',10)
        self.publish_timer = self.create_timer(0.5,self.publish_battery)
        self.drain_timer = self.create_timer(10.0,self.drain_battery)
        self.declare_parameter('drain_rate', 1.0)   #method

    def publish_battery(self):
        msg = Float32()
        msg.data = self.battery_level
        self.publisher.publish(msg)

    def drain_battery(self):
        if self.battery_level > 0:
            drain_rate = self.get_parameter('drain_rate').value
            self.battery_level = self.battery_level - drain_rate


def main(args=None):
    rclpy.init(args=args)

    battery_node = BatteryNode()

    rclpy.spin(battery_node)

    battery_node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()