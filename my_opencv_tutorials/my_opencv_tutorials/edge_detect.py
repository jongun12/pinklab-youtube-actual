import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from rcl_interfaces.msg import ParameterDescriptor, IntegerRange, SetParametersResult

class EdgeDetector(Node):
    def __init__(self):
        super().__init__('canny_edge_detector')

        self.get_logger().info("Start Canny Edge Detector.")

        # Create Subscriber
        self.subscription = self.create_subscription(
            Image, '/image_raw',
            self.image_callback,
            10)

        # Create Publisher
        self.publisher = self.create_publisher(
            Image,
            '/image_edge',
            10)
        
        # Declare Parameters
        param_desc_threshold1 = ParameterDescriptor(
            description='Canny threshold1',
            integer_range=[IntegerRange(from_value=0, to_value=255, step=1)],
        )
        param_desc_threshold2 = ParameterDescriptor(
            description='Canny threshold2',
            integer_range=[IntegerRange(from_value=0, to_value=255, step=1)],
        )

        self.declare_parameter('threshold1', 100, param_desc_threshold1)
        self.declare_parameter('threshold2', 200, param_desc_threshold2)

        threshold1 = self.get_parameter('threshold1').value
        threshold2 = self.get_parameter('threshold2').value

        self.get_logger().info("Initial saturation_scale : " + str(threshold1))
        self.get_logger().info("Initial value_scale : " + str(threshold2))

        self.add_on_set_parameters_callback(self.parameter_callback)

        # Initialize CV bridge
        self.cv_bridge = CvBridge()

    def parameter_callback(self, params):
        for param in params:
            self.get_logger().info(param.name + " is changed to " + str(param.value))
        
        return SetParametersResult(successful=True)
    
    def image_callback(self, msg):
        # Get parameters
        threshold1 = self.get_parameter('threshold1').value
        threshold2 = self.get_parameter('threshold2').value

        cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        gray_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray_image,threshold1,threshold2)
        edge_msg = self.cv_bridge.cv2_to_imgmsg(edges, encoding='mono8')

        self.publisher.publish(edge_msg)
    
def main():
    rclpy.init()
    node = EdgeDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()