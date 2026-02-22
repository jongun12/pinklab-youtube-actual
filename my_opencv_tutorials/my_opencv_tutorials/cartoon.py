import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from rcl_interfaces.msg import ParameterDescriptor, IntegerRange, SetParametersResult

class CartoonStyler(Node):
    def __init__(self):
        super().__init__('cartoon_styler')

        self.get_logger().info("Start Cartoon Styler.")

        # Create Subscriber
        self.subscription = self.create_subscription(
            Image, '/image_raw',
            self.image_callback,
            10)

        # Create Publisher
        self.publisher = self.create_publisher(
            Image,
            '/image_cartoon',
            10)
        
        # Declare Parameters
        param_desc_sigma_color = ParameterDescriptor(
            description='Bilateral filter sigma_color',
            integer_range=[IntegerRange(from_value=0, to_value=100, step=1)],
        )
        param_desc_space = ParameterDescriptor(
            description='Bilateral filter sigma_space',
            integer_range=[IntegerRange(from_value=0, to_value=25, step=1)],
        )

        self.declare_parameter('sigma_color', 20, param_desc_sigma_color)
        self.declare_parameter('sigma_space', 5, param_desc_space)

        sigma_color = self.get_parameter('sigma_color').value
        sigma_space = self.get_parameter('sigma_space').value

        self.get_logger().info("Initial sigma_color : " + str(sigma_color))
        self.get_logger().info("Initial sigma_space : " + str(sigma_space))

        self.add_on_set_parameters_callback(self.parameter_callback)

        # Initialize CV bridge
        self.cv_bridge = CvBridge()

    def parameter_callback(self, params):
        for param in params:
            self.get_logger().info(param.name + " is changed to " + str(param.value))
        
        return SetParametersResult(successful=True)
    
    def image_callback(self, msg):
        # Get parameters
        sigma_color = self.get_parameter('sigma_color').value
        sigma_space = self.get_parameter('sigma_space').value

        cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        blr = cv2.bilateralFilter(cv_image,-1, sigma_color,sigma_space)

        edge = 255 - cv2.Canny(cv_image, 80, 120)
        edge = cv2.cvtColor(edge,cv2.COLOR_GRAY2BGR)

        cartoon_image = cv2.bitwise_and(blr, edge)

        cartoon_msg = self.cv_bridge.cv2_to_imgmsg(cartoon_image, encoding='bgr8')

        self.publisher.publish(cartoon_msg)
    
def main():
    rclpy.init()
    node = CartoonStyler()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()