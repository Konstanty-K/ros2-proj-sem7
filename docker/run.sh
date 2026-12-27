#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="tb3_vision_control:jazzy"
CONTAINER_NAME="tb3_vision_dev"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

FORCE_BUILD=false
SHELL_MODE=false
DEV_MODE=false

while (($#)); do
    case "$1" in
        --build)
            FORCE_BUILD=true
            shift
            ;;
        --shell)
            SHELL_MODE=true
            shift
            ;;
        --dev)
            DEV_MODE=true
            shift
            ;;
        *)
            break
            ;;
    esac
done

docker rm -f "$CONTAINER_NAME" 2>/dev/null || true

if $FORCE_BUILD || ! docker image inspect "$IMAGE_NAME" >/dev/null 2>&1; then
    docker build -t "$IMAGE_NAME" -f "$REPO_ROOT/docker/Dockerfile" "$REPO_ROOT"
fi

xhost +local:docker > /dev/null

DEVICE_ARGS=()
if [ -e /dev/video0 ]; then
    DEVICE_ARGS+=(--device=/dev/video0:/dev/video0)
fi

if [ -d /dev/dri ]; then
    DEVICE_ARGS+=(--device=/dev/dri:/dev/dri)
fi

MOUNT_ARGS=()
if $DEV_MODE; then
    MOUNT_ARGS+=(-v "$REPO_ROOT/ros2_ws/src:/ros2_ws/src:rw")
fi

if $SHELL_MODE; then
    CONTAINER_COMMAND=(bash)
else
    CONTAINER_COMMAND=(ros2 launch tb3_vision_control vision_teleop.launch.py "$@")
fi

docker run -it --rm \
    --name "$CONTAINER_NAME" \
    --net=host \
    --ipc=host \
    -e DISPLAY="${DISPLAY:-}" \
    -e QT_X11_NO_MITSHM=1 \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    "${MOUNT_ARGS[@]}" \
    "${DEVICE_ARGS[@]}" \
    "$IMAGE_NAME" \
    "${CONTAINER_COMMAND[@]}"