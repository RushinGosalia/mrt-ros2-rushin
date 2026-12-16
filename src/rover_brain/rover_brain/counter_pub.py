import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from rclpy.qos import QoSProfile, ReliabilityPolicy

class CounterPub(Node) :
    def __init__(self) :
        super().__init__('counter_pub')
        self.qos_profile = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.publisher = self.create_publisher(Int32, '/counter', self.qos_profile)
        self.publish_timer = self.create_timer(0.01, self.publish_numbers)
        self.num = 0
        self.timer = None

    def publish_numbers(self) :
        self.num += 1
        self.get_logger().info(f'Publishing: {self.num}')
        num = Int32()
        num.data = self.num
        self.publisher.publish(num)

        if self.timer is None :
            self.timer = self.create_timer(30, self.tim)

    def tim(self) :
        self.get_logger().info(f'Total numbers published = {self.num}')
        self.timer.cancel()
        self.publish_timer.cancel()
 

def main(args=None):
    rclpy.init(args=args)

    counter_pub = CounterPub()

    rclpy.spin(counter_pub)

    counter_pub.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()