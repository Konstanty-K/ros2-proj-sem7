import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class VisionController(Node):
    def __init__(self):
        # Nazwa node'a widoczna później w `ros2 node list`
        super().__init__('vision_controller')

        # Narzędzie do konwersji ROS Image <-> OpenCV (NumPy)
        self.bridge = CvBridge()

        # Rejestracja subskrybenta: (typ_wiadomości, nazwa_topica, callback, głębokość_kolejki)
        # Głębokość kolejki = 1 dla wideo oznacza: przetwarzaj zawsze najświeższą klatkę, nie buduj opóźnienia
        self.subscription = self.create_subscription(
            Image,
            '/image_raw',
            self.image_callback,
            1
        )
        self.get_logger().info('VisionController uruchomiony. Czekam na klatki z /image_raw...')

    def image_callback(self, msg: Image):
        # 1. Konwersja wiadomości ROS -> obraz OpenCV (BGR)
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # 2. Pobranie wymiarów klatki (wysokość, szerokość) i wyznaczenie środka Y
        height, width = frame.shape[:2]
        mid_y = height // 2

        # 3. Rysowanie linii podziału i etykiet stref (GÓRA = przód, DÓŁ = tył)
        cv2.line(frame, (0, mid_y), (width, mid_y), (0, 255, 255), 2)
        cv2.putText(frame, 'FORWARD', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, 'BACKWARD', (10, height - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # 4. Wyświetlenie podglądu
        cv2.imshow('TB3 Vision Control', frame)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = VisionController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()