from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # 1. Deklaracja argumentów CLI (widocznych potem pod flagą --show-args)
    use_sim_arg = DeclareLaunchArgument(
        'use_sim',
        default_value='true',
        description='Uruchom symulator TurtleBot3 w Gazebo (ustaw false dla fizycznego robota)'
    )
    linear_speed_arg = DeclareLaunchArgument(
        'linear_speed',
        default_value='0.2',
        description='Prędkość liniowa robota [m/s]'
    )
    use_aruco_arg = DeclareLaunchArgument(
        'use_aruco',
        default_value='true',
        description='true = sterowanie markerem ArUco, false = sterowanie kliknięciem myszy'
    )

    # Obiekty odczytujące wartości tych argumentów w momencie startu
    use_sim = LaunchConfiguration('use_sim')
    linear_speed = LaunchConfiguration('linear_speed')
    use_aruco = LaunchConfiguration('use_aruco')


    # 2. Podpięcie gotowego launcha Gazebo (uruchamiane tylko gdy use_sim == true)
    gazebo_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('turtlebot3_gazebo'),
                'launch',
                'empty_world.launch.py',
            ])
        ),
        condition=IfCondition(use_sim),
    )

    # 3. Sterownik kamery USB (odpowiednik: ros2 run usb_cam usb_cam_node_exe)
    usb_cam_node = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam',
        output='screen',
        parameters=[{
            'pixel_format': 'mjpeg2rgb',
            'image_width': 640,
            'image_height': 480,
            'framerate': 30.0,
        }]
    )

    # 4. Twój node sterujący (odpowiednik: ros2 run tb3_vision_control vision_controller)
    vision_controller_node = Node(
        package='tb3_vision_control',
        executable='vision_controller',
        name='vision_controller',
        output='screen',
        condition=UnlessCondition(use_aruco),
        parameters=[{
            'linear_speed': ParameterValue(linear_speed, value_type=float),
        }],
    )

    aruco_controller_node = Node(
        package='tb3_vision_control',
        executable='aruco_controller',
        name='aruco_controller',
        output='screen',
        condition=IfCondition(use_aruco),
        parameters=[{
            'linear_speed': ParameterValue(linear_speed, value_type=float),
        }],
    )

    return LaunchDescription([
        use_sim_arg,
        linear_speed_arg,
        use_aruco_arg,
        gazebo_sim,
        usb_cam_node,
        vision_controller_node,
        aruco_controller_node,
    ])