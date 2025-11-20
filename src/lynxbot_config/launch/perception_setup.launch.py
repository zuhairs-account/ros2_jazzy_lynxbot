import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import SetEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_name = 'lynxbot_config'
    pkg_share = get_package_share_directory(pkg_name)

    # 1. Paths
    urdf_file = os.path.join(pkg_share, 'urdf', 'zed2.urdf.xacro')
    world_file = os.path.join(pkg_share, 'worlds', 'cave.world')

    # 2. Process XACRO
    doc = xacro.parse(open(urdf_file))
    xacro.process_doc(doc)
    robot_desc = {'robot_description': doc.toxml()}

    # 3. GAZEBO CONFIGURATION (Crucial for custom meshes!)
    # We append the workspace path so Gazebo finds 'model://lynxbot_config/...'
    # Assuming workspace is at ~/ros2_ws/src
    workspace_path = os.path.join(pkg_share, '..', '..', '..', 'src')

    # NOTE: In binary installs, we might need to point to the install/share directory
    # But for meshes, Gazebo often looks for the 'src' path if developed locally.
    # A safer bet for installed packages is adding the share directory:
    gazebo_model_path = os.path.join(pkg_share, 'models')

    # 4. Nodes

    # Start Gazebo Server
    start_gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world_file, 'extra_gazebo_args': '--verbose'}.items()
    )

    # Start Gazebo Client
    start_gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gzclient.launch.py')
        )
    )

    # Publish Static TF
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_desc]
    )

    # Spawn Camera Model (It's technically a robot to Gazebo)
    spawn_camera = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'zed2_camera'],
        output='screen'
    )

    return LaunchDescription([
        # Update GAZEBO_MODEL_PATH so it finds your Cave
        SetEnvironmentVariable(name='GAZEBO_MODEL_PATH', value=[gazebo_model_path]),

        start_gazebo_server,
        start_gazebo_client,
        robot_state_publisher,
        spawn_camera
    ])
