import cv2
import rclpy
from cv_bridge import CvBridge
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node
from sensor_msgs.msg import Image


class BaseVisionNode(Node):
    """Klasa bazowa obsługująca całą infrastrukturę ROS 2 + HUD OpenCV."""

    WINDOW_NAME = 'TB3 Vision Control'

    def __init__(self, node_name: str):
        super().__init__(node_name)

        self.declare_parameter('linear_speed', 0.2)
        self.declare_parameter('deadzone_px', 40)
        self.linear_speed = float(self.get_parameter('linear_speed').value)
        self.deadzone_px = int(self.get_parameter('deadzone_px').value)

        self.bridge = CvBridge()
        self.target_linear_x = 0.0
        self.window_ready = False

        self.image_sub = self.create_subscription(Image, '/image_raw', self._image_callback, 1)
        self.cmd_pub = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.cmd_timer = self.create_timer(0.1, self._publish_cmd)

        self.get_logger().info(
            f'{node_name} gotowy (linear_speed={self.linear_speed} m/s, '
            f'deadzone=+-{self.deadzone_px} px). Spacja = STOP.'
        )

    def on_frame(self, frame, mid_y: int) -> None:
        """Hook do nadpisania w klasie potomnej (jak _process() w Godot)."""
        raise NotImplementedError

    def set_command_from_y(self, y: float, mid_y: int) -> None:
        """Wspólna logika stref: GÓRA = przód, DEADZONE = STOP, DÓŁ = tył."""
        if y < mid_y - self.deadzone_px:
            self.target_linear_x = self.linear_speed
        elif y > mid_y + self.deadzone_px:
            self.target_linear_x = -self.linear_speed
        else:
            self.target_linear_x = 0.0

    def _publish_cmd(self) -> None:
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.twist.linear.x = self.target_linear_x
        self.cmd_pub.publish(msg)

    def stop_robot(self) -> None:
        self.target_linear_x = 0.0
        self._publish_cmd()

    def _draw_hud(self, frame, mid_y: int) -> None:
        height, width = frame.shape[:2]
        top_dz = max(0, mid_y - self.deadzone_px)
        bot_dz = min(height - 1, mid_y + self.deadzone_px)

        # Żółta linia środka + szare granice strefy martwej
        cv2.line(frame, (0, mid_y), (width, mid_y), (0, 255, 255), 2)
        if self.deadzone_px > 0:
            cv2.line(frame, (0, top_dz), (width, top_dz), (180, 180, 180), 1)
            cv2.line(frame, (0, bot_dz), (width, bot_dz), (180, 180, 180), 1)

        cv2.putText(frame, 'FORWARD', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, 'BACKWARD', (10, height - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        if self.target_linear_x > 0.0:
            status, color = f'CMD: FORWARD ({self.target_linear_x:+.2f} m/s)', (0, 255, 0)
        elif self.target_linear_x < 0.0:
            status, color = f'CMD: BACKWARD ({self.target_linear_x:+.2f} m/s)', (0, 0, 255)
        else:
            status, color = 'CMD: STOP', (200, 200, 200)

        cv2.putText(frame, status, (10, max(55, top_dz - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    def _image_callback(self, msg: Image) -> None:
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        mid_y = frame.shape[0] // 2

        if not self.window_ready:
            cv2.namedWindow(self.WINDOW_NAME, cv2.WINDOW_NORMAL)
            self.window_ready = True

        self.on_frame(frame, mid_y)
        self._draw_hud(frame, mid_y)

        cv2.imshow(self.WINDOW_NAME, frame)
        if (cv2.waitKey(1) & 0xFF) == ord(' '):
            self.target_linear_x = 0.0


def run_node(node_cls, args=None):
    """Wspólny launcher rclpy — klasy potomne nie powielają boilerplate try/finally."""
    node = None
    try:
        rclpy.init(args=args)
        node = node_cls()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            if node is not None:
                if rclpy.ok():
                    node.stop_robot()
                node.destroy_node()
        finally:
            try:
                cv2.destroyAllWindows()
            finally:
                if rclpy.ok():
                    rclpy.shutdown()