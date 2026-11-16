#ifndef FRANKA_TELEOP_ROS2__FALCON_JOINT_IMPEDANCE_CONTROLLER_HPP_
#define FRANKA_TELEOP_ROS2__FALCON_JOINT_IMPEDANCE_CONTROLLER_HPP_

#include <memory>
#include <string>
#include <vector>
#include <array>
#include <mutex>

#include "controller_interface/controller_interface.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/state.hpp"
#include "std_msgs/msg/float64_multi_array.hpp"
#include <Eigen/Dense>

namespace franka_teleop_ros2 {

class FalconJointImpedanceController : public controller_interface::ControllerInterface {
 public:
  controller_interface::CallbackReturn on_init() override;
  
  controller_interface::InterfaceConfiguration command_interface_configuration() const override;
  
  controller_interface::InterfaceConfiguration state_interface_configuration() const override;
  
  controller_interface::CallbackReturn on_configure(
      const rclcpp_lifecycle::State& previous_state) override;
  
  controller_interface::CallbackReturn on_activate(
      const rclcpp_lifecycle::State& previous_state) override;
  
  controller_interface::CallbackReturn on_deactivate(
      const rclcpp_lifecycle::State& previous_state) override;
  
  controller_interface::return_type update(
      const rclcpp::Time& time, const rclcpp::Duration& period) override;

 private:
  static constexpr int num_joints = 7;
  
  std::string arm_id_;
  double workspace_scale_;
  
  Eigen::Matrix<double, 7, 1> k_gains_;
  Eigen::Matrix<double, 7, 1> d_gains_;
  Eigen::Matrix<double, 7, 1> q_;
  Eigen::Matrix<double, 7, 1> dq_;
  Eigen::Matrix<double, 7, 1> q_d_;
  Eigen::Matrix<double, 7, 1> dq_filtered_;
  
  std::array<double, 3> velocity_command_;
  std::mutex command_mutex_;
  
  rclcpp::Subscription<std_msgs::msg::Float64MultiArray>::SharedPtr command_sub_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr feedback_pub_;
  
  void updateJointStates();
  void commandCallback(const std_msgs::msg::Float64MultiArray::SharedPtr msg);
};

}  // namespace franka_teleop_ros2

#endif  // FRANKA_TELEOP_ROS2__FALCON_JOINT_IMPEDANCE_CONTROLLER_HPP_
