import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from rclpy.qos import QoSProfile, ReliabilityPolicy


class CounterSub(Node) :
    def __init__(self) :
        super().__init__('counter_sub')
        self.number = 0
        self.missing = 0
        self.first_message = True
        self.qos_profile = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        self.subscriber = self.create_subscription(Int32, '/counter', self.number_check, self.qos_profile)
        self.timer = None

    def number_check (self,num) :

        if self.first_message :
            self.number = num.data
            self.first_message = False
            self.get_logger().info(f'First number received = {self.number}')

        else :
            previous_number = self.number
            self.number = num.data
            missing = self.number - previous_number - 1
            self.missing = self.missing + missing

        if self.timer is None :
            self.timer = self.create_timer(30, self.print_missing)

    def print_missing(self) :
        self.get_logger().info(f'Total numbers missing = {self.missing}')
        self.timer.cancel()

def main(args=None):
    rclpy.init(args=args)

    counter_sub = CounterSub()

    rclpy.spin(counter_sub)

    counter_sub.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()