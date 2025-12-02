import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    AppendEnvironmentVariable, # Key change: Append, don't Set
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, TextSubstitution
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    # --- 1. Configuration Variables ---
    pkg_name = 'lynxbot_config'
    pkg_share = get_package_share_directory(pkg_name)# Path to the 'share' folder (so Gazebo can find 'model://lynxbot_config/...')
    # This goes one level up from the package share directory
    install_share_path = os.path.dirname(pkg_share)
    
    # Path to your custom models (so Gazebo can find 'model://my_cave_model')
    gazebo_models_path = os.path.join(pkg_share, 'models')
    
    # Paths
    urdf_file = os.path.join(pkg_share, 'urdf', 'static_zed2.urdf.xacro')
    world_file = os.path.join(pkg_share, 'worlds', 'cave.world')
    gazebo_resource_path = os.path.join(pkg_share, 'models')

    # Launch Configurations (Arguments)
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )

    # --- 2. Process XACRO ---
    # Robustly process the URDF file
    processed_urdf = xacro.process_file(urdf_file)
    robot_desc = {'robot_description': processed_urdf.toxml()}

    # --- 2. Environment Setup ---
    # CRITICAL FIX: We append to the path so we don't lose default models (sun/ground_plane)
    # We add two paths: 
    # 1. The 'share' folder (to resolve package:// or model://lynxbot_config)
    # 2. The 'models' folder (to resolve model://my_cave_model)
    set_gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH', 
        value=install_share_path + ':' + gazebo_models_path
    )

    # --- 4. Nodes & Actions ---
    
    # A. Start Gazebo Sim
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            # -r: Run immediately (no pause)
            # world_file: The path to your cave.world
            'gz_args': ['-r ', world_file]
        }.items(),
    )

    # B. Robot State Publisher (Publishes TFs for the Camera)
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[
            robot_desc,
            {'use_sim_time': use_sim_time}
        ]
    )

    # Spawn Camera Model
    spawn_camera = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'zed2_static_camera',
            '-topic', 'robot_description' 
            # Note: We removed -x -y -z because the URDF "fixed" joint handles position now.
        ],
        output='screen'
    )

    # D. Bridge: Gazebo -> ROS 2
    # This is CRITICAL. The Gazebo plugin inside the URDF might do this automatically,
    # but explicitly bridging is safer for complex data like Point Clouds if the plugin fails.
    # For now, we rely on the 'libgazebo_ros_camera.so' plugin you added to the URDF.
    # If that fails, we would add a 'ros_gz_bridge' node here (like in the Unitree example).
    # D. Bridge: Gazebo -> ROS 2
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': os.path.join(pkg_share, 'config', 'ros_gz_bridge.yaml'),
            'qos_overrides./tf_static.publisher.durability': 'transient_local',
        }],
        arguments=[
            # Clock (Essential for simulation time)
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            
            # RGB Image: GZ Topic -> ROS Topic
            '/zed/zed_node/rgb/image_rect_color@sensor_msgs/msg/Image[gz.msgs.Image',
            
            # Camera Info: GZ Topic -> ROS Topic
            '/zed/zed_node/rgb/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
            
            # Depth/PointCloud: GZ Topic -> ROS Topic
            # Note: Use PointCloudPacked for depth cameras in GZ Sim
            '/zed/zed_node/point_cloud/cloud_registered@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked',
            
            # TF: Bridge dynamic transforms if your camera moves (optional for static)
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/tf_static@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'
        ],
        output='screen'
    )

    # E. Visualization (Rviz2)
    # (Optional: You can remove this if you prefer to launch Rviz separately)
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', os.path.join(pkg_share, 'config', 'view_camera.rviz')],
        parameters=[{'use_sim_time': use_sim_time}],
        # Only launch if a config file exists (to prevent errors), or remove the argument
        condition=None 
    )

    return LaunchDescription([
        declare_use_sim_time,
        set_gz_resource_path,
        
        gz_sim,
        robot_state_publisher_node,
        spawn_camera,
        bridge,
        rviz_node # Uncomment if you have an rviz config
    ])