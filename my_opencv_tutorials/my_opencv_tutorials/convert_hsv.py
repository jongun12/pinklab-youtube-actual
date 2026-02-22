import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from rcl_interfaces.msg import ParameterDescriptor, FloatingPointRange, SetParametersResult

class HsvConverter(Node):
    def __init__(self):
        super().__init__('hsv_converter')

        # Create Subscriber
        self.subscription = self.create_subscription(
            Image, '/image_raw',
            self.image_callback,
            10)

        # Create Publisher
        self.publisher = self.create_publisher(
            Image,
            '/image_hsv',
            10)
        
        # Declare Parameters
        param_desc_saturation_scale = ParameterDescriptor(
            description='Saturation scale factor',
            floating_point_range=[FloatingPointRange(from_value=0.0, to_value=2.0, step=0.01)],
        )
        param_desc_value_scale = ParameterDescriptor(
            description='Value scale factor',
            floating_point_range=[FloatingPointRange(from_value=0.0, to_value=2.0, step=0.01)],
        )

        self.declare_parameter('saturation_scale', 1.0, param_desc_saturation_scale)
        self.declare_parameter('value_scale', 1.0, param_desc_value_scale)

        saturation_scale = self.get_parameter('saturation_scale').value
        value_scale = self.get_parameter('value_scale').value

        self.get_logger().info("Initial saturation_scale : " + str(saturation_scale))
        self.get_logger().info("Initial value_scale : " + str(value_scale))

        self.add_on_set_parameters_callback(self.parameter_callback)

        # Initialize CV bridge
        self.cv_bridge = CvBridge()

    def parameter_callback(self, params):
        for param in params:
            self.get_logger().info(param.name + " is changed to " + str(param.value))
        
        return SetParametersResult(successful=True)
    
    def image_callback(self, msg):
        # Get parameters
        saturation_scale = self.get_parameter('saturation_scale').value
        value_scale = self.get_parameter('value_scale').value

        cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        hsv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
        H, S, V = cv2.split(hsv_image)

        S = np.clip(S * saturation_scale, 0, 255).astype(np.uint8)
        V = np.clip(V * value_scale, 0, 255).astype(np.uint8)
        hsv_image = cv2.merge((H,S,V))

        result_img = cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)
        hsv_msg = self.cv_bridge.cv2_to_imgmsg(result_img, encoding='bgr8')

        self.publisher.publish(hsv_msg)
    
def main():
    rclpy.init()
    node = HsvConverter()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()