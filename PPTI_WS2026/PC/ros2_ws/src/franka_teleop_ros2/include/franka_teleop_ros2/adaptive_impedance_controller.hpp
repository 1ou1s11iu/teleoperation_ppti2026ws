#pragma once

#include <memory>
#include <string>
#include <vector>
#include <mutex>
#include <queue>

#include "controller_interface/controller_interface.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/node_interfaces/lifecycle_node_interface.hpp"
#include "rclcpp_lifecycle/state.hpp"

#include "std_msgs/msg/float64_multi_array.hpp"
#include "geometry_msgs/msg/wrench_stamped.hpp"

#include <Eigen/Dense>

namespace franka_teleop_ros2 {

class AdaptiveImpedanceController : public controller_interface::ControllerInterface {
public:
  AdaptiveImpedanceController();
  
  controller_interface::InterfaceConfiguration command_interface_configuration() const override;
  controller_interface::InterfaceConfiguration state_interface_configuration() const override;
  
  controller_interface::CallbackReturn on_init() override;
  controller_interface::CallbackReturn on_configure(const rclcpp_lifecycle::State& previous_state) override;
  controller_interface::CallbackReturn on_activate(const rclcpp_lifecycle::State& previous_state) override;
  controller_interface::CallbackReturn on_deactivate(const rclcpp_lifecycle::State& previous_state) override;
  
  controller_interface::return_type update(const rclcpp::Time& time, const rclcpp::Duration& period) override;

private:
  // ROS2 interfaces
  rclcpp::Subscription<std_msgs::msg::Float64MultiArray>::SharedPtr command_sub_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr feedback_pub_;
  
  // Parameters
  double translational_stiffness_{150.0};
  double rotational_stiffness_{10.0};
  double nullspace_stiffness_{20.0};
  double workspace_scale_{4.0};
  
  // State variables
  Eigen::Vector3d position_d_;
  Eigen::Quaterniond orientation_d_;
  Eigen::Matrix<double, 7, 1> q_d_nullspace_;
  
  Eigen::Matrix<double, 6, 6> cartesian_stiffness_;
  Eigen::Matrix<double, 6, 6> cartesian_damping_;
  
  // Command queue
  std::mutex command_mutex_;
  std::queue<std::vector<double>> command_queue_;
  
  // Callbacks
  void commandCallback(const std_msgs::msg::Float64MultiArray::SharedPtr msg);
  
  // Utility
  Eigen::Matrix<double, 7, 1> saturateTorqueRate(
      const Eigen::Matrix<double, 7, 1>& tau_d_calculated,
      const Eigen::Matrix<double, 7, 1>& tau_J_d);
  
  const double delta_tau_max_{1.0};
  bool first_update_{true};
};

}  // namespace franka_teleop_ros2
