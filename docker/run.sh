#!/usr/bin/env bash
set -e

IMAGE_NAME="tb3_vision_control:jazzy"
CONTAINER_NAME="tb3_vision_dev"
REPO_ROOT="$(cd $(dirname "$(realpath "$0")")/.. && pwd)"

# Zezwól lokalnym kontenerom Dockera na rysowanie okien (Gazebo, OpenCV) na ekranie hosta
xhost +local:docker > /dev/null

# Opcjonalne podpięcie kamery (nie wywali błędu, jeśli laptop/PC chwilowo nie ma /dev/video0)
CAMERA_ARGS=""
if [ -e /dev/video0 ]; then
    CAMERA_ARGS="--device=/dev/video0:/dev/video0"
fi

# Opcjonalne wsparcie GPU (Mesa/Intel/AMD) dla Gazebo
GPU_ARGS=""
if [ -d /dev/dri ]; then
    GPU_ARGS="--device=/dev/dri:/dev/dri"
fi

docker run -it --rm \
    --name "$CONTAINER_NAME" \
    --net=host \
    --ipc=host \
    -e DISPLAY="$DISPLAY" \
    -e QT_X11_NO_MITSHM=1 \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    -v "$REPO_ROOT":/ros2_ws/src/project_repo:rw \
    $CAMERA_ARGS \
    $GPU_ARGS \
    "$IMAGE_NAME"