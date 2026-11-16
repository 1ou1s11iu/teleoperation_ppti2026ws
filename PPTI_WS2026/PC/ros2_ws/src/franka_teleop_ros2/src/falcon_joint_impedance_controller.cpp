#include "franka_teleop_ros2/falcon_joint_impedance_controller.hpp"
#include <cmath>

namespace franka_teleop_ros2 {

using Vector7d = Eigen::Matrix<double, 7, 1>;

controller_interface::CallbackReturn FalconJointImpedanceController::on_init() {
  try {
    auto_declare<std::string>("arm_id", "");
    auto_declare<std::vector<double>>("k_gains", {600.0, 600.0, 600.0, 400.0, 300.0, 200.0, 100.0});
    auto_declare<std::vector<double>>("d_gains", {50.0, 50.0, 50.0, 30.0, 20.0, 10.0, 5.0});
    auto_declare<double>("workspace_scale", 4.0);
  } catch (const std::exception& e) {
    RCLCPP_ERROR(get_node()->get_logger(), "Exception: %s", e.what());
    return controller_interface::CallbackReturn::ERROR;
  }
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::CallbackReturn FalconJointImpedanceController::on_configure(
    const rclcpp_lifecycle::State&) {
  
  arm_id_ = get_node()->get_parameter("arm_id").as_string();
  
  auto k = get_node()->get_parameter("k_gains").as_double_array();
  auto d = get_node()->get_parameter("d_gains").as_double_array();
  
  if (k.size() != 7 || d.size() != 7) {
    RCLCPP_ERROR(get_node()->get_logger(), "Invalid gains size");
    return controller_interface::CallbackReturn::ERROR;
  }
  
  for (size_t i = 0; i < 7; ++i) {
    k_gains_(i) = k[i];
    d_gains_(i) = d[i];
  }
  
  workspace_scale_ = get_node()->get_parameter("workspace_scale").as_double();
  
  command_sub_ = get_node()->create_subscription<std_msgs::msg::Float64MultiArray>(
      "~/command", 10,
      [this](const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
        commandCallback(msg);
      });
  
  feedback_pub_ = get_node()->create_publisher<std_msgs::msg::Float64MultiArray>(
      "~/feedback", 10);
  
  RCLCPP_INFO(get_node()->get_logger(), "Falcon Joint Impedance Controller configured");
  RCLCPP_INFO(get_node()->get_logger(), "Workspace scale: %.2f", workspace_scale_);
  
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::InterfaceConfiguration
FalconJointImpedanceController::command_interface_configuration() const {
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  
  for (int i = 1; i <= num_joints; ++i) {
    config.names.push_back(arm_id_ + "_joint" + std::to_string(i) + "/effort");
  }
  
  return config;
}

controller_interface::InterfaceConfiguration
FalconJointImpedanceController::state_interface_configuration() const {
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  
  for (int i = 1; i <= num_joints; ++i) {
    config.names.push_back(arm_id_ + "_joint" + std::to_string(i) + "/position");
    config.names.push_back(arm_id_ + "_joint" + std::to_string(i) + "/velocity");
  }
  
  return config;
}

controller_interface::CallbackReturn FalconJointImpedanceController::on_activate(
    const rclcpp_lifecycle::State&) {
  
  updateJointStates();
  q_d_ = q_;
  dq_filtered_.setZero();
  velocity_command_.fill(0.0);
  
  RCLCPP_INFO(get_node()->get_logger(), "Controller activated");
  RCLCPP_INFO(get_node()->get_logger(), "Initial joints: [%.3f, %.3f, %.3f, %.3f, %.3f, %.3f, %.3f]",
              q_(0), q_(1), q_(2), q_(3), q_(4), q_(5), q_(6));
  
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::CallbackReturn FalconJointImpedanceController::on_deactivate(
    const rclcpp_lifecycle::State&) {
  return controller_interface::CallbackReturn::SUCCESS;
}

void FalconJointImpedanceController::updateJointStates() {
  for (size_t i = 0; i < num_joints; ++i) {
    q_(i) = state_interfaces_[2 * i].get_value();
    dq_(i) = state_interfaces_[2 * i + 1].get_value();
  }
}

void FalconJointImpedanceController::commandCallback(
    const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
  if (msg->data.size() >= 3) {
    std::lock_guard<std::mutex> lock(command_mutex_);
    velocity_command_[0] = msg->data[0];
    velocity_command_[1] = msg->data[1];
    velocity_command_[2] = msg->data[2];
  }
}

controller_interface::return_type FalconJointImpedanceController::update(
    const rclcpp::Time&, const rclcpp::Duration& period) {
  
  updateJointStates();
  
  std::array<double, 3> vel_cmd;
  {
    std::lock_guard<std::mutex> lock(command_mutex_);
    vel_cmd = velocity_command_;
  }
  
  // 更新目标位置（前3个关节）
  q_d_(0) += vel_cmd[0] * workspace_scale_ * period.seconds();
  q_d_(1) += vel_cmd[1] * workspace_scale_ * period.seconds();
  q_d_(2) += vel_cmd[2] * workspace_scale_ * period.seconds();
  
  // 阻抗控制
  const double kAlpha = 0.99;
  dq_filtered_ = (1 - kAlpha) * dq_filtered_ + kAlpha * dq_;
  
  Vector7d tau_d = k_gains_.cwiseProduct(q_d_ - q_) + d_gains_.cwiseProduct(-dq_filtered_);
  
  // 发送力矩命令
  for (int i = 0; i < num_joints; ++i) {
    command_interfaces_[i].set_value(tau_d(i));
  }
  
  // 力反馈：使用关节误差的前3维作为反馈力
  // 简化版：直接用位置误差 * 刚度作为反馈力
  auto feedback_msg = std_msgs::msg::Float64MultiArray();
  feedback_msg.data.resize(3);
  
  // 将关节空间误差映射到笛卡尔空间（简化版）
  // 使用前3个关节的力矩作为反馈，缩放到合理范围
  double force_scale = 0.5;  // 力反馈缩放系数
  feedback_msg.data[0] = -tau_d(0) * force_scale;
  feedback_msg.data[1] = -tau_d(1) * force_scale;
  feedback_msg.data[2] = -tau_d(2) * force_scale;
  
  // 限制反馈力幅度（防止过大）
  double max_force = 3.0;  // 最大3N
  for (int i = 0; i < 3; ++i) {
    if (std::abs(feedback_msg.data[i]) > max_force) {
      feedback_msg.data[i] = std::copysign(max_force, feedback_msg.data[i]);
    }
  }
  
  feedback_pub_->publish(feedback_msg);
  
  return controller_interface::return_type::OK;
}

}  // namespace franka_teleop_ros2

#include "pluginlib/class_list_macros.hpp"
PLUGINLIB_EXPORT_CLASS(franka_teleop_ros2::FalconJointImpedanceController,
                       controller_interface::ControllerInterface)
