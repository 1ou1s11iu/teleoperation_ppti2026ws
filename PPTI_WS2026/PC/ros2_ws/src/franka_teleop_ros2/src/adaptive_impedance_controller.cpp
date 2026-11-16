#include "franka_teleop_ros2/adaptive_impedance_controller.hpp"
#include <pluginlib/class_list_macros.hpp>
#include <Eigen/Dense>

namespace franka_teleop_ros2 {

AdaptiveImpedanceController::AdaptiveImpedanceController()
    : controller_interface::ControllerInterface() {}

controller_interface::CallbackReturn AdaptiveImpedanceController::on_init() {
  try {
    // 获取参数
    auto_declare<double>("translational_stiffness", 150.0);
    auto_declare<double>("rotational_stiffness", 10.0);
    auto_declare<double>("nullspace_stiffness", 20.0);
    auto_declare<double>("workspace_scale", 4.0);
    auto_declare<std::vector<std::string>>("joints", std::vector<std::string>());
  } catch (const std::exception & e) {
    RCLCPP_ERROR(get_node()->get_logger(), "Exception during init: %s", e.what());
    return controller_interface::CallbackReturn::ERROR;
  }
  
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::InterfaceConfiguration 
AdaptiveImpedanceController::command_interface_configuration() const {
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  
  for (int i = 1; i <= 7; ++i) {
    config.names.push_back("fr3_joint" + std::to_string(i) + "/effort");
  }
  
  return config;
}

controller_interface::InterfaceConfiguration 
AdaptiveImpedanceController::state_interface_configuration() const {
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  
  for (int i = 1; i <= 7; ++i) {
    config.names.push_back("fr3_joint" + std::to_string(i) + "/position");
    config.names.push_back("fr3_joint" + std::to_string(i) + "/velocity");
  }
  
  return config;
}

controller_interface::CallbackReturn AdaptiveImpedanceController::on_configure(
    const rclcpp_lifecycle::State&) {
  
  // 获取参数
  translational_stiffness_ = get_node()->get_parameter("translational_stiffness").as_double();
  rotational_stiffness_ = get_node()->get_parameter("rotational_stiffness").as_double();
  nullspace_stiffness_ = get_node()->get_parameter("nullspace_stiffness").as_double();
  workspace_scale_ = get_node()->get_parameter("workspace_scale").as_double();
  
  // 订阅速度命令
  command_sub_ = get_node()->create_subscription<std_msgs::msg::Float64MultiArray>(
      "~/command", 10,
      std::bind(&AdaptiveImpedanceController::commandCallback, this, std::placeholders::_1));
  
  // 发布力反馈
  feedback_pub_ = get_node()->create_publisher<std_msgs::msg::Float64MultiArray>(
      "~/feedback", 10);
  
  // 初始化刚度和阻尼矩阵
  cartesian_stiffness_.setIdentity();
  cartesian_stiffness_.topLeftCorner(3, 3) = 
      translational_stiffness_ * Eigen::Matrix3d::Identity();
  cartesian_stiffness_.bottomRightCorner(3, 3) = 
      rotational_stiffness_ * Eigen::Matrix3d::Identity();
  
  cartesian_damping_.setIdentity();
  cartesian_damping_.topLeftCorner(3, 3) = 
      2.0 * std::sqrt(translational_stiffness_) * Eigen::Matrix3d::Identity();
  cartesian_damping_.bottomRightCorner(3, 3) = 
      2.0 * std::sqrt(rotational_stiffness_) * Eigen::Matrix3d::Identity();
  
  RCLCPP_INFO(get_node()->get_logger(), "Adaptive Impedance Controller configured");
  RCLCPP_INFO(get_node()->get_logger(), "Translational stiffness: %.1f", translational_stiffness_);
  RCLCPP_INFO(get_node()->get_logger(), "Workspace scale: %.1f", workspace_scale_);
  
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::CallbackReturn AdaptiveImpedanceController::on_activate(
    const rclcpp_lifecycle::State&) {
  
  // 读取初始关节位置
  std::vector<double> initial_joint_positions;
  for (size_t i = 0; i < 7; ++i) {
    initial_joint_positions.push_back(state_interfaces_[i * 2].get_value());
  }
  
  // 设置初始目标位置（这里简化，实际应该通过正运动学计算）
  position_d_.setZero();
  position_d_ << 0.307, 0.0, 0.486;  // 机器人的典型初始末端位置
  
  orientation_d_.coeffs() << 0.0, 0.0, 0.0, 1.0;
  
  // 保存nullspace配置
  for (size_t i = 0; i < 7; ++i) {
    q_d_nullspace_(i) = initial_joint_positions[i];
  }
  
  first_update_ = true;
  
  RCLCPP_INFO(get_node()->get_logger(), "Adaptive Impedance Controller activated");
  
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::CallbackReturn AdaptiveImpedanceController::on_deactivate(
    const rclcpp_lifecycle::State&) {
  // 释放所有力矩
  for (size_t i = 0; i < 7; ++i) {
    command_interfaces_[i].set_value(0.0);
  }
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::return_type AdaptiveImpedanceController::update(
    const rclcpp::Time&, const rclcpp::Duration& period) {
  
  // 获取速度命令并更新目标位置
  std::vector<double> command;
  {
    std::lock_guard<std::mutex> lock(command_mutex_);
    if (!command_queue_.empty()) {
      command = command_queue_.front();
      command_queue_.pop();
    }
  }
  
  // 用速度命令更新目标位置
  if (command.size() == 3) {
    for (int i = 0; i < 3; ++i) {
      position_d_[i] += command[i] * workspace_scale_ * period.seconds();
    }
  }
  
  // 读取当前关节状态
  Eigen::Matrix<double, 7, 1> q, dq;
  for (size_t i = 0; i < 7; ++i) {
    q(i) = state_interfaces_[i * 2].get_value();      // position
    dq(i) = state_interfaces_[i * 2 + 1].get_value(); // velocity
  }
  
  // 简化的正运动学（实际应该使用libfranka或KDL）
  // 这里我们假设一个固定的当前位置用于演示
  Eigen::Vector3d position = position_d_; // 简化：假设已到达目标
  
  // 计算位置误差
  Eigen::Matrix<double, 6, 1> error;
  error.head(3) = position - position_d_;
  error.tail(3).setZero(); // 简化：忽略姿态误差
  
  // 阻抗控制：F = -K*error - D*velocity
  Eigen::Matrix<double, 6, 1> F_impedance;
  F_impedance = -cartesian_stiffness_ * error;
  
  // 简化的雅可比矩阵（实际应该从模型计算）
  Eigen::Matrix<double, 6, 7> jacobian;
  jacobian.setZero();
  jacobian.topLeftCorner(3, 7).setIdentity(); // 简化
  
  // 计算关节力矩：tau = J^T * F
  Eigen::Matrix<double, 7, 1> tau_task = jacobian.transpose() * F_impedance;
  
  // Nullspace控制
  Eigen::Matrix<double, 7, 1> tau_nullspace;
  tau_nullspace = nullspace_stiffness_ * (q_d_nullspace_ - q) - 
                  2.0 * std::sqrt(nullspace_stiffness_) * dq;
  
  // 总力矩
  Eigen::Matrix<double, 7, 1> tau_d = tau_task + tau_nullspace * 0.1; // 缩放nullspace
  
  // 力矩限幅
  tau_d = saturateTorqueRate(tau_d, tau_d); // 简化
  
  // 发送力矩命令
  for (size_t i = 0; i < 7; ++i) {
    command_interfaces_[i].set_value(tau_d(i));
  }
  
  // 发布力反馈
  auto feedback_msg = std_msgs::msg::Float64MultiArray();
  feedback_msg.data = {F_impedance(0), F_impedance(1), F_impedance(2)};
  feedback_pub_->publish(feedback_msg);
  
  return controller_interface::return_type::OK;
}

void AdaptiveImpedanceController::commandCallback(
    const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
  std::lock_guard<std::mutex> lock(command_mutex_);
  command_queue_.push(msg->data);
  
  // 限制队列大小
  while (command_queue_.size() > 10) {
    command_queue_.pop();
  }
}

Eigen::Matrix<double, 7, 1> AdaptiveImpedanceController::saturateTorqueRate(
    const Eigen::Matrix<double, 7, 1>& tau_d_calculated,
    const Eigen::Matrix<double, 7, 1>& tau_J_d) {
  Eigen::Matrix<double, 7, 1> tau_d_saturated{};
  for (size_t i = 0; i < 7; i++) {
    double difference = tau_d_calculated[i] - tau_J_d[i];
    tau_d_saturated[i] =
        tau_J_d[i] + std::max(std::min(difference, delta_tau_max_), -delta_tau_max_);
  }
  return tau_d_saturated;
}

}  // namespace franka_teleop_ros2

PLUGINLIB_EXPORT_CLASS(
    franka_teleop_ros2::AdaptiveImpedanceController,
    controller_interface::ControllerInterface)
