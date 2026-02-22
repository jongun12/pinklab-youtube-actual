import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class OpticalFlowPublisher(Node):
    def __init__(self):
        super().__init__('cartoon_styler')

        self.get_logger().info("Start OpticalFlowPublisher.")

        # Create Subscriber
        self.subscription = self.create_subscription(
            Image, '/image_raw',
            self.image_callback,
            10)

        # Create Publisher
        self.publisher = self.create_publisher(
            Image,
            '/image_optical_vector',
            10)

        # Initialize CV bridge
        self.cv_bridge = CvBridge()
        self.prev_gray = None
    
    def image_callback(self, msg):
        current_frame = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        current_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)

        if self.prev_gray is None:
            self.prev_gray = current_gray
            return

        flow = cv2.calcOpticalFlowFarneback(self.prev_gray,current_gray,None,0.5,3,15,3,5,1.2,0)

        flow_vec_img = current_frame.copy()
        self.draw_flow_vectors(flow_vec_img, flow, step=16)

        flow_vec_msg = self.cv_bridge.cv2_to_imgmsg(flow_vec_img, encoding='bgr8')
        flow_vec_msg.header = msg.header
        self.publisher.publish(flow_vec_msg)

        self.prev_gray = current_gray

    def draw_flow_vectors(self, frame, flow, step=16):
        h, w = frame.shape[:2]

        for y in range(0,h,step):
            for x in range(0,w,step):
                fx, fy = flow[y,x]
                end_x = int(x+fx)
                end_y = int(y+fy)

                cv2.arrowedLine(frame,(x,y),(end_x,end_y),color=(0,255,0),thickness=1,tipLength=0.4)
    
def main():
    rclpy.init()
    node = OpticalFlowPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()