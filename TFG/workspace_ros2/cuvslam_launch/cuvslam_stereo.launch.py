from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # TODO 1: Declara 2 argumentos con DeclareLaunchArgument:
    #   - 'use_sim_time'       (default_value='true')
    #   - 'enable_slam_viz'    (default_value='false')  # desactivado para el benchmark
    arg_use_sim_time = DeclareLaunchArgument(
    'use_sim_time',
    default_value='true',
    description='Use simulation time'
)



    # TODO 2: Define un ComposableNode llamado 'visual_slam_node' con:
    #   - package='isaac_ros_visual_slam'
    #   - plugin='nvidia::isaac_ros::visual_slam::VisualSlamNode'
    #   - remappings:
    #       ('visual_slam/image_0', '/camera/left/image_raw'),
    #       ('visual_slam/camera_info_0', '/camera/left/camera_info'),
    #       ('visual_slam/image_1', '/camera/right/image_raw'),
    #       ('visual_slam/camera_info_1', '/camera/right/camera_info'),
    #   - parameters=[{
    #       'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool),
    #       'rectified_images': True,
    #       'enable_image_denoising': False,
    #       'enable_slam_visualization': ParameterValue(LaunchConfiguration('enable_slam_viz'), value_type=bool),
    #       'enable_observations_view': False,
    #       'enable_landmarks_view': False,
    #       'base_frame': 'base_link',
    #       'camera_optical_frames': ['camera_left_link', 'camera_right_link'],
    #       'publish_odom_to_base_tf': False,
    #       'publish_map_to_odom_tf': False,
    #     }]
    #   (publish_*_tf en False para no pisar el TF odom->base_link del ground truth)
    container = ComposableNodeContainer(
    name='visual_slam_launch_container',
    namespace='',
    package='rclcpp_components',
    executable='component_container',
    composable_node_descriptions=[
        ComposableNode(
            package='isaac_ros_visual_slam',
            plugin='nvidia::isaac_ros::visual_slam::VisualSlamNode',
            name='visual_slam_node',
            remappings=[
                ('visual_slam/image_0', '/camera/left/image_raw'),
                ('visual_slam/camera_info_0', '/camera/left/camera_info'),
                ('visual_slam/image_1', '/camera/right/image_raw'),
                ('visual_slam/camera_info_1', '/camera/right/camera_info'),
            ],
            parameters=[{
                'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool),
                'rectified_images': True,
                'enable_image_denoising': False,
                'enable_slam_visualization': ParameterValue(LaunchConfiguration('enable_slam_viz'), value_type=bool),
                'enable_observations_view': False,
                'enable_landmarks_view': False,
                'base_frame': 'base_link',
                'camera_optical_frames': ['camera_left_link', 'camera_right_link'],
                'publish_odom_to_base_tf': False,
                'publish_map_to_odom_tf': False,
            }],
        ),
    ],
    output='screen',
)
    # TODO 3: Envuelve 'visual_slam_node' en un ComposableNodeContainer:
    #   - name='visual_slam_launch_container'
    #   - namespace=''
    #   - package='rclcpp_components'
    #   - executable='component_container'
    #   - composable_node_descriptions=[visual_slam_node]
    #   - output='screen'
    arg_enable_slam_viz = DeclareLaunchArgument(
    'enable_slam_viz',
    default_value='false',
    description='Enable SLAM visualization'
)

    # TODO 4: Devuelve LaunchDescription([...]) con los 2 argumentos y el container.
    return LaunchDescription([
        arg_use_sim_time,
        arg_enable_slam_viz,
        container
    ])