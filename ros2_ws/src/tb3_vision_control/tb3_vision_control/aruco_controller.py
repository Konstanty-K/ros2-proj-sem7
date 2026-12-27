import cv2
from tb3_vision_control.base_vision_node import BaseVisionNode, run_node


class ArucoController(BaseVisionNode):
    """Sterowanie TurtleBotem przez znacznik ArUco — dopisujemy tylko logikę wizji."""

    def __init__(self):
        super().__init__('aruco_controller')

        # Kompatybilność API: OpenCV 4.7+ (ArucoDetector) vs OpenCV 4.6 w Ubuntu 24.04
        if hasattr(cv2.aruco, 'ArucoDetector'):
            self._dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
            self._detector = cv2.aruco.ArucoDetector(self._dict, cv2.aruco.DetectorParameters())
        else:
            self._dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
            self._params = cv2.aruco.DetectorParameters_create()
            self._detector = None

    def _detect(self, gray):
        if self._detector is not None:
            return self._detector.detectMarkers(gray)
        return cv2.aruco.detectMarkers(gray, self._dict, parameters=self._params)

    def on_frame(self, frame, mid_y: int) -> None:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = self._detect(gray)

        # 1. Fail-closed: brak markera w kadrze -> natychmiastowy STOP
        if ids is None or len(corners) == 0:
            self.target_linear_x = 0.0
            return

        # 2. Środek pierwszego wykrytego markera (średnia współrzędnych 4 narożników)
        pts = corners[0][0]
        cx = int(pts[:, 0].mean())
        cy = int(pts[:, 1].mean())

        # 3. Decyzja góra / deadzone / dół (dziedziczona z BaseVisionNode)
        self.set_command_from_y(cy, mid_y)

        # 4. Rysowanie obrysu markera i punktu środka na podglądzie
        cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        cv2.circle(frame, (cx, cy), 6, (255, 0, 255), -1)


def main(args=None):
    run_node(ArucoController, args)


if __name__ == '__main__':
    main()