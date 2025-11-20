#!/bin/bash

echo "Waiting for controller_manager..."
sleep 3

echo "Setting joint_trajectory_controller parameters..."
ros2 param set /controller_manager joint_trajectory_controller.joints \
"['j_c1_rf', 'j_thigh_rf', 'j_tibia_rf', 'j_c1_rm', 'j_thigh_rm', 'j_tibia_rm', 'j_c1_rr', 'j_thigh_rr', 'j_tibia_rr', 'j_c1_lf', 'j_thigh_lf', 'j_tibia_lf', 'j_c1_lm', 'j_thigh_lm', 'j_tibia_lm', 'j_c1_lr', 'j_thigh_lr', 'j_tibia_lr']"

ros2 param set /controller_manager joint_trajectory_controller.command_interfaces "['position']"
ros2 param set /controller_manager joint_trajectory_controller.state_interfaces "['position', 'velocity']"

# Load and configure the controller
echo "Loading controller..."
ros2 control load_controller joint_trajectory_controller

# Configure it (this is where it reads the parameters)
echo "Configuring controller..."
ros2 service call /controller_manager/configure_controller controller_manager_msgs/srv/ConfigureController "{name: 'joint_trajectory_controller'}"

# Activate it
echo "Activating controller..."
ros2 service call /controller_manager/switch_controller controller_manager_msgs/srv/SwitchController "{
  activate_controllers: ['joint_trajectory_controller'],
  deactivate_controllers: [],
  strictness: 1,
  activate_asap: true
}"

echo "Controller loaded and active!"
