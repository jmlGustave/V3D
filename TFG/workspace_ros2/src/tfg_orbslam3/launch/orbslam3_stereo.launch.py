import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    settings_file = os.path.join(get_package_share_directory('tfg_orbslam3'), 'config', 'turtlebot3_isaac_stereo.yaml')

    # 4 argumentos con DeclareLaunchArgument:
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Usar tiempo de simulación'
    )
    use_viewer_arg = DeclareLaunchArgument(
        'use_viewer',
        default_value='false',
        description='Usar visor 3D de ORB-SLAM3'
    )
    record_tum_arg = DeclareLaunchArgument(
        'record_tum',
        default_value='true',
        description='Grabar trayectoria en formato TUM'
    )
    output_file_arg = DeclareLaunchArgument(
        'output_file',
        default_value='/colcon_ws/bags/trajectory_orbslam3.tum',
        description='Fichero de salida para la trayectoria TUM'
    )
    # TODO 3: Define el nodo 'stereo_orbslam3_node' (package='tfg_orbslam3',
    #         executable='stereo_orbslam3_node', output='screen') con estos parameters:
    #   - 'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool)
    #   - 'voc_file': '/opt/ORB_SLAM3/Vocabulary/ORBvoc.txt'
    #   - 'settings_file': settings_file
    #   - 'use_viewer': ParameterValue(LaunchConfiguration('use_viewer'), value_type=bool)
    #   - 'odom_topic': '/orbslam3/odom'
    stereo_orbslam3_node = Node(
        package='tfg_orbslam3',
        executable='stereo_orbslam3_node',
        name='stereo_orbslam3_node',
        output='screen',
        parameters=[
            {
                'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool)
            },
            {
                'voc_file': '/opt/ORB_SLAM3/Vocabulary/ORBvoc.txt'
            },
            {
                'settings_file': settings_file
            },
            {
                'use_viewer': ParameterValue(LaunchConfiguration('use_viewer'), value_type=bool)
            },
            {
                'odom_topic': '/orbslam3/odom'
            }
        ]
    ) 

    # 4: Define el nodo 'tum_trajectory_logger' (package='tfg_ros2_core',
    #         executable='tum_trajectory_logger', name='orbslam3_tum_logger', output='screen')
    #         con condition=IfCondition(LaunchConfiguration('record_tum')) y parameters:
    #   - 'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool)
    #   - 'odom_topic': '/orbslam3/odom'
    #   - 'output_file': LaunchConfiguration('output_file')
    tum_trajectory_logger = Node(
        package='tfg_ros2_core',
        executable='tum_trajectory_logger',
        name='orbslam3_tum_logger',
        output='screen',
        condition=IfCondition(LaunchConfiguration('record_tum')),
        parameters=[
            {
                'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool)
            },
            {
                'odom_topic': '/orbslam3/odom'
            },
            {
                'output_file': LaunchConfiguration('output_file')
            }
        ]
    )
    return LaunchDescription([
        use_sim_time_arg,
        use_viewer_arg,
        record_tum_arg,
        output_file_arg,
        stereo_orbslam3_node,
        tum_trajectory_logger
    ])