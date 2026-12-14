import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger
from rover_interfaces.srv import SetMode
from rclpy.callback_groups import ReentrantCallbackGroup


class HealthNode(Node):
    def __init__(self):
        super().__init__('health_node')
        self.create_service(Trigger, '/self_check', self.on_check)

    def on_check(self, request, response):
        response.success = True
        response.message = 'all systems ok'
        return response


class ModeServer(Node):
    def __init__(self):
        super().__init__('mode_server')
        self.mode = 'IDLE'
        self.client_group = ReentrantCallbackGroup()
        self.check_client = self.create_client(Trigger, '/self_check',callback_group=self.client_group)
        self.create_service(SetMode, '/set_mode', self.on_set_mode)

    async def on_set_mode(self, request, response):
        if request.mode == 'AUTONOMOUS':
            future = self.check_client.call_async(Trigger.Request())
            result = await future
            if not result.success:
                response.success = False
                response.message = 'self check failed'
                return response
        self.mode = request.mode
        response.success = True
        response.message = f'mode is now {self.mode}'
        return response


def main_health():
    rclpy.init()
    rclpy.spin(HealthNode())


def main_mode():
    rclpy.init()
    rclpy.spin(ModeServer())