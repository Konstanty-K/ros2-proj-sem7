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

# Automatyczne ładowanie underlay (ROS Jazzy) i overlay (naszej paczki, gdy już powstanie)
RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc && \
    echo "[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash" >> /root/.bashrc

CMD ["bash"]