#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/float64_multi_array.hpp>
#include <falcon/core/FalconDevice.h>
#include <falcon/firmware/FalconFirmwareNovintSDK.h>
#include <falcon/util/FalconFirmwareBinaryNvent.h>
#include <falcon/kinematic/FalconKinematicStamper.h>
#include <chrono>

class LeaderFalconNode : public rclcpp::Node {
public:
  LeaderFalconNode() : Node("leader_falcon_node") {
    
    RCLCPP_INFO(get_logger(), "Initializing Leader Falcon Node...");
    
    // Publisher for commands
    command_pub_ = create_publisher<std_msgs::msg::Float64MultiArray>(
        "/falcon_joint_impedance_controller/command", 10);
    
    // Subscriber for feedback
    feedback_sub_ = create_subscription<std_msgs::msg::Float64MultiArray>(
        "/falcon_joint_impedance_controller/feedback", 10,
        std::bind(&LeaderFalconNode::feedbackCallback, this, std::placeholders::_1));
    
    // Initialize Falcon
    if (!initFalcon()) {
      RCLCPP_ERROR(get_logger(), "Failed to initialize Falcon device");
      return;
    }
    
    falcon_.setFalconKinematic<libnifalcon::FalconKinematicStamper>();
    
    if (!homingFalcon()) {
      RCLCPP_ERROR(get_logger(), "Failed to home Falcon device");
      return;
    }
    
    last_position_ = falcon_.getPosition();
    
    RCLCPP_INFO(get_logger(), "Initial position: [%.3f, %.3f, %.3f]", 
                last_position_[0], last_position_[1], last_position_[2]);
    
    // Timer for haptic loop @1kHz
    timer_ = create_wall_timer(
        std::chrono::milliseconds(1),
        std::bind(&LeaderFalconNode::hapticsLoop, this));
    
    RCLCPP_INFO(get_logger(), "Leader Falcon Node started successfully");
    RCLCPP_INFO(get_logger(), "Move the Falcon to feel the workspace!");
  }
  
  ~LeaderFalconNode() {
    if (falcon_.isOpen()) {
      std::array<double, 3> zero_force = {0.0, 0.0, 0.0};
      falcon_.setForce(zero_force);
      for (int i = 0; i < 10; ++i) {
        falcon_.runIOLoop();
      }
      falcon_.close();
    }
  }

private:
  bool initFalcon() {
    RCLCPP_INFO(get_logger(), "Opening Falcon device...");
    
    unsigned int count = 0;
    if (!falcon_.getDeviceCount(count)) {
      RCLCPP_ERROR(get_logger(), "Failed to get device count");
      return false;
    }
    
    RCLCPP_INFO(get_logger(), "Found %u Falcon devices", count);
    
    if (count == 0) {
      RCLCPP_ERROR(get_logger(), "No Falcon devices found!");
      return false;
    }
    
    if (!falcon_.open(0)) {
      RCLCPP_ERROR(get_logger(), "Cannot open Falcon device");
      return false;
    }
    
    RCLCPP_INFO(get_logger(), "Falcon device opened");
    
    // Set firmware
    falcon_.setFalconFirmware<libnifalcon::FalconFirmwareNovintSDK>();
    
    if (falcon_.isFirmwareLoaded()) {
      RCLCPP_INFO(get_logger(), "Firmware already loaded");
      return true;
    }
    
    // Load firmware
    RCLCPP_INFO(get_logger(), "Loading firmware...");
    for (int i = 0; i < 10; ++i) {
      if (falcon_.getFalconFirmware()->loadFirmware(
              true,
              libnifalcon::NOVINT_FALCON_NVENT_FIRMWARE_SIZE,
              const_cast<uint8_t*>(libnifalcon::NOVINT_FALCON_NVENT_FIRMWARE))) {
        RCLCPP_INFO(get_logger(), "Firmware loaded successfully!");
        return true;
      }
      rclcpp::sleep_for(std::chrono::milliseconds(100));
    }
    
    RCLCPP_ERROR(get_logger(), "Failed to load firmware");
    return false;
  }
  
  bool homingFalcon() {
    RCLCPP_INFO(get_logger(), "Starting Falcon homing procedure...");
    RCLCPP_INFO(get_logger(), "Please move the Falcon in all directions to calibrate!");
    
    bool homed = false;
    int homing_attempts = 0;
    const int max_attempts = 500;
    
    while (!homed && homing_attempts < max_attempts) {
      falcon_.runIOLoop();
      
      if (falcon_.getFalconFirmware()->isHomed()) {
        homed = true;
        RCLCPP_INFO(get_logger(), "Falcon homed successfully!");
        break;
      }
      
      if (homing_attempts % 100 == 0) {
        RCLCPP_INFO(get_logger(), "Homing... please keep moving the Falcon (%d/%d)", 
                    homing_attempts, max_attempts);
      }
      
      homing_attempts++;
      rclcpp::sleep_for(std::chrono::milliseconds(5));
    }
    
    if (!homed) {
      RCLCPP_WARN(get_logger(), "Homing timeout, but continuing anyway...");
    }
    
    for (int i = 0; i < 100; ++i) {
      falcon_.runIOLoop();
    }
    
    return true;
  }
  
  void hapticsLoop() {
    if (!falcon_.isOpen()) return;
    
    // Run IO loop
    falcon_.runIOLoop();
    
    // Get current position
    auto position = falcon_.getPosition();
    
    static int counter = 0;
    if (++counter % 1000 == 0) {
      RCLCPP_INFO(get_logger(), "Position: [%.4f, %.4f, %.4f]", 
                  position[0], position[1], position[2]);
    }
    
    // Compute velocity
    double dt = 0.001;
    std::array<double, 3> velocity;
    for (int i = 0; i < 3; ++i) {
      velocity[i] = (position[i] - last_position_[i]) / dt * workspace_scale_;
      last_position_[i] = position[i];
    }
    
    // Publish command
    auto msg = std_msgs::msg::Float64MultiArray();
    msg.data = {velocity[0], velocity[1], velocity[2]};
    command_pub_->publish(msg);
    
    // Apply force feedback
    falcon_.setForce(feedback_force_);
  }
  
  void feedbackCallback(const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
    if (msg->data.size() >= 3) {
      feedback_force_[0] = msg->data[0];
      feedback_force_[1] = msg->data[1];
      feedback_force_[2] = msg->data[2];
    }
  }
  
  libnifalcon::FalconDevice falcon_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr command_pub_;
  rclcpp::Subscription<std_msgs::msg::Float64MultiArray>::SharedPtr feedback_sub_;
  rclcpp::TimerBase::SharedPtr timer_;
  
  std::array<double, 3> last_position_{0, 0, 0};
  std::array<double, 3> feedback_force_{0, 0, 0};
  double workspace_scale_{4.0};
};

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<LeaderFalconNode>());
  rclcpp::shutdown();
  return 0;
}
