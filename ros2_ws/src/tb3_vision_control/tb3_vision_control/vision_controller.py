import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from geometry_msgs.msg import TwistStamped
from sensor_msgs.msg import Image

WINDOW_NAME = 'TB3 Vision Control'


class VisionController(Node):
    def __init__(self):
        # Nazwa node'a widoczna później w `ros2 node list`
        super().__init__('vision_controller')

        # Parametr ROS 2 — można go nadpisać przy starcie bez edycji kodu
        self.declare_parameter('linear_speed', 0.2)
        self.linear_speed = float(self.get_parameter('linear_speed').value)

        # Narzędzie do konwersji ROS Image <-> OpenCV (NumPy)
        self.bridge = CvBridge()

        # Stan sterowania: mysz zmienia cel, timer wysyła go ze stałą częstotliwością
        self.target_linear_x = 0.0
        self.last_click = None
        self.frame_height = None

        cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
        cv2.setMouseCallback(WINDOW_NAME, self.on_mouse)

        # Rejestracja subskrybenta: (typ_wiadomości, nazwa_topica, callback, głębokość_kolejki)
        # Głębokość kolejki = 1 dla wideo oznacza: przetwarzaj zawsze najświeższą klatkę, nie buduj opóźnienia
        self.subscription = self.create_subscription(
            Image,
            '/image_raw',
            self.image_callback,
            1
        )

        # Publisher dla TurtleBot
        self.cmd_pub = self.create_publisher(
            TwistStamped,
            '/cmd_vel',
            10
        )

        # Pętla sterująca 10 Hz (camera independent)
        self.cmd_timer = self.create_timer(0.1, self.publish_cmd)


        self.get_logger().info(
            f'VisionController gotowy (linear_speed={self.linear_speed} m/s). '
            'LPM góra/dół = jazda, PPM lub Spacja = STOP.'
        )

    def on_mouse(self, event, x, y, flags, param):
        if self.frame_height is None:
            return

        if event == cv2.EVENT_LBUTTONDOWN:
            mid_y = self.frame_height // 2
            self.last_click = (x, y)
            if y < mid_y:
                self.target_linear_x = self.linear_speed
                self.get_logger().info(f'Klik ({x}, {y}) -> FORWARD ({self.target_linear_x:+.2f} m/s)')
            else:
                self.target_linear_x = -self.linear_speed
                self.get_logger().info(f'Klik ({x}, {y}) -> BACKWARD ({self.target_linear_x:+.2f} m/s)')

        elif event == cv2.EVENT_RBUTTONDOWN:
            self.last_click = None
            self.target_linear_x = 0.0
            self.get_logger().info('PPM -> STOP (0.00 m/s)')

    def publish_cmd(self):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.twist.linear.x = self.target_linear_x
        self.cmd_pub.publish(msg)

    def stop_robot(self):
        self.target_linear_x = 0.0
        self.publish_cmd()

    def image_callback(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        height, width = frame.shape[:2]
        self.frame_height = height
        mid_y = height // 2

        # Linie stref i etykiety
        cv2.line(frame, (0, mid_y), (width, mid_y), (0, 255, 255), 2)
        cv2.putText(frame, 'FORWARD (LPM)', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, 'BACKWARD (LPM)', (10, height - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        if self.last_click is not None:
            cv2.circle(frame, self.last_click, 8, (255, 255, 0), -1)

        # HUD z bieżącą komendą
        if self.target_linear_x > 0.0:
            status = f'CMD: FORWARD ({self.target_linear_x:+.2f} m/s)'
            color = (0, 255, 0)
        elif self.target_linear_x < 0.0:
            status = f'CMD: BACKWARD ({self.target_linear_x:+.2f} m/s)'
            color = (0, 0, 255)
        else:
            status = 'CMD: STOP (PPM / Space)'
            color = (200, 200, 200)

        cv2.putText(frame, status, (10, mid_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow(WINDOW_NAME, frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord(' '):
            self.last_click = None
            self.target_linear_x = 0.0
            self.get_logger().info('Spacja -> STOP (0.00 m/s)')


def main(args=None):
    rclpy.init(args=args)
    node = VisionController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.stop_robot()
        cv2.destroyAllWindows()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()