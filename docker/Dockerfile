FROM osrf/ros:jazzy-desktop

ENV DEBIAN_FRONTEND=noninteractive
# TurtleBot3 wymaga zadeklarowania modelu (burger / waffle / waffle_pi)
ENV TURTLEBOT3_MODEL=burger

# Instalacja symulatora, sterownika kamery USB i narzędzi OpenCV/ROS
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-jazzy-turtlebot3 \
    ros-jazzy-turtlebot3-gazebo \
    ros-jazzy-usb-cam \
    ros-jazzy-cv-bridge \
    ros-jazzy-rqt-image-view \
    python3-opencv \
    python3-colcon-common-extensions \
    v4l-utils \
    && rm -rf /var/lib/apt/lists/*

# Katalog roboczy dla naszego workspace'u ROS 2
WORKDIR /ros2_ws

COPY ros2_ws/src /ros2_ws/src

RUN bash -lc "source /opt/ros/jazzy/setup.bash && colcon build --packages-select tb3_vision_control"

COPY docker/entrypoint.sh /ros_entrypoint.sh
RUN chmod +x /ros_entrypoint.sh

ENTRYPOINT ["/ros_entrypoint.sh"]
CMD ["ros2", "launch", "tb3_vision_control", "vision_teleop.launch.py"]