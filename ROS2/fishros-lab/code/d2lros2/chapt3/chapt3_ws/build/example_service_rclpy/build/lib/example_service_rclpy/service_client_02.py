#1/usr/bin/env python3
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class ServiceClient02(Node):
    def __init__(self, name):
        super().__init__(name)
        self.get_logger().info("Node has launched: %s" % name)
        self.add_ints_client_ = self.create_client(AddTwoInts, "add_two_ints_srv")

    def result_callback_(self, result_future):
        response = result_future.result()
        self.get_logger().info(f"Received the result: {response.sum}")
        

    def send_request(self, a, b):
        while rclpy.ok() and self.add_ints_client_.wait_for_service(1) == False:
            self.get_logger().info(f"Waiting for service start....")

        request = AddTwoInts.Request()
        request.a = a
        request.b = b
        # Python use add_done_callback() function to add callback function
        self.add_ints_client_.call_async(request).add_done_callback(self.result_callback_)


def main(args = None):
    rclpy.init(args = args)

    node = ServiceClient02("service_client_02")

    node.send_request(3, 4)

    rclpy.spin(node)
    rclpy.shutdown()