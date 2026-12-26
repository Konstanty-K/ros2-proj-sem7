#!/usr/bin/env bash
set -e

IMAGE_NAME="tb3_vision_control:jazzy"
CONTAINER_NAME="tb3_vision_dev"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

xhost +local:docker > /dev/null

CAMERA_ARGS=""
if [ -e /dev/video0 ]; then
    CAMERA_ARGS="--device=/dev/video0:/dev/video0"
fi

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
    -v "$REPO_ROOT/ros2_ws/src":/ros2_ws/src:rw \
    $CAMERA_ARGS \
    $GPU_ARGS \
    "$IMAGE_NAME"