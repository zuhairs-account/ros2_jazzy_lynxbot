from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_dir = get_package_share_directory('your_robot_description_package')
    param_file = os.path.join(pkg_dir, 'config', 'octomap_params.yaml')

    octomap_node = Node(
        package='octomap_server',
        executable='octomap_server_node',
        parameters=[param_file],
        remappings=[
            # Tell the octomap server to listen to the ZED camera's point cloud topic
            ('cloud_in', '/zed/zed_node/point_cloud/cloud_registered')
        ],
        output='screen'
    )

    # Since the robot isn't moving, the TF (coordinate frame) from the camera 
    # to the map frame is STATIC. This is already handled by your URDF and 
    # robot_state_publisher, but if there was no robot, you would use a 
    # static_transform_publisher here.

    return LaunchDescription([
        octomap_node
    ])