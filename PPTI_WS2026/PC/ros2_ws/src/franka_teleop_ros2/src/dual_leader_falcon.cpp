#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/float64_multi_array.hpp>
#include <array>

class DualLeaderFalconNode : public rclcpp::Node {
public:
  DualLeaderFalconNode() : Node("dual_leader_falcon_node") {
    // 声明参数
    declare_parameter<std::string>("arm_namespace", "left_arm");
    declare_parameter<std::string>("falcon_topic", "/falcon1/position");
    declare_parameter<std::string>("controller_name", "left_falcon_controller");
    declare_parameter<double>("workspace_scale", 4.0);
    
    // 获取参数
    arm_namespace_ = get_parameter("arm_namespace").as_string();
    falcon_topic_ = get_parameter("falcon_topic").as_string();
    controller_name_ = get_parameter("controller_name").as_string();
    workspace_scale_ = get_parameter("workspace_scale").as_double();
    
    RCLCPP_INFO(get_logger(), "Initializing Falcon Node for %s", arm_namespace_.c_str());
    RCLCPP_INFO(get_logger(), "Subscribing to: %s", falcon_topic_.c_str());
    
    // 构建完整的topic名称
    std::string command_topic = "/" + arm_namespace_ + "/" + controller_name_ + "/command";
    std::string feedback_topic = "/" + arm_namespace_ + "/" + controller_name_ + "/feedback";
    std::string force_feedback_topic = falcon_topic_;
    // 将 "/falcon1/position" 改为 "/falcon1/force_feedback"
    size_t pos = force_feedback_topic.find("/position");
    if (pos != std::string::npos) {
      force_feedback_topic.replace(pos, 9, "/force_feedback");
    }
    
    // 创建发布者和订阅者
    command_pub_ = create_publisher<std_msgs::msg::Float64MultiArray>(command_topic, 10);
    feedback_sub_ = create_subscription<std_msgs::msg::Float64MultiArray>(
        feedback_topic, 10,
        std::bind(&DualLeaderFalconNode::feedbackCallback, this, std::placeholders::_1));
    
    falcon_position_sub_ = create_subscription<std_msgs::msg::Float64MultiArray>(
        falcon_topic_, 10,
        std::bind(&DualLeaderFalconNode::falconPositionCallback, this, std::placeholders::_1));
    
    force_feedback_pub_ = create_publisher<std_msgs::msg::Float64MultiArray>(
        force_feedback_topic, 10);
    
    // 创建定时器 @1kHz
    timer_ = create_wall_timer(
        std::chrono::milliseconds(1),
        std::bind(&DualLeaderFalconNode::publishForceFeedback, this));
    
    RCLCPP_INFO(get_logger(), "Publishing commands to: %s", command_topic.c_str());
    RCLCPP_INFO(get_logger(), "Publishing force feedback to: %s", force_feedback_topic.c_str());
    RCLCPP_INFO(get_logger(), "Node started successfully!");
  }

private:
  void falconPositionCallback(const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
    if (msg->data.size() < 3) {
      RCLCPP_WARN(get_logger(), "Invalid position data size: %zu", msg->data.size());
      return;
    }
    
    std::array<double, 3> position = {msg->data[0], msg->data[1], msg->data[2]};
    
    if (!position_initialized_) {
      last_position_ = position;
      last_update_time_ = now();
      position_initialized_ = true;
      RCLCPP_INFO(get_logger(), "Initial position: [%.4f, %.4f, %.4f]",
                  position[0], position[1], position[2]);
      return;
    }
    
    auto current_time = now();
    double dt = (current_time - last_update_time_).seconds();
    
    if (dt < 0.0001) return;
    
    // 计算速度
    std::array<double, 3> velocity;
    for (int i = 0; i < 3; ++i) {
      velocity[i] = (position[i] - last_position_[i]) / dt * workspace_scale_;
      last_position_[i] = position[i];
    }
    
    // 发布命令
    auto cmd_msg = std_msgs::msg::Float64MultiArray();
    cmd_msg.data = {velocity[0], velocity[1], velocity[2]};
    command_pub_->publish(cmd_msg);
    
    last_update_time_ = current_time;
    
    // 每秒打印一次
    static auto last_print = std::chrono::steady_clock::now();
    auto now_steady = std::chrono::steady_clock::now();
    if (std::chrono::duration_cast<std::chrono::seconds>(now_steady - last_print).count() >= 1) {
      RCLCPP_INFO(get_logger(), "[%s] Pos: [%.3f, %.3f, %.3f] | Vel: [%.3f, %.3f, %.3f]",
                  arm_namespace_.c_str(),
                  position[0], position[1], position[2],
                  velocity[0], velocity[1], velocity[2]);
      last_print = now_steady;
    }
  }
  
  void feedbackCallback(const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
    if (msg->data.size() >= 3) {
      feedback_force_[0] = msg->data[0];
      feedback_force_[1] = msg->data[1];
      feedback_force_[2] = msg->data[2];
    }
  }
  
  void publishForceFeedback() {
    auto msg = std_msgs::msg::Float64MultiArray();
    msg.data = {feedback_force_[0], feedback_force_[1], feedback_force_[2]};
    force_feedback_pub_->publish(msg);
  }
  
  // 参数
  std::string arm_namespace_;
  std::string falcon_topic_;
  std::string controller_name_;
  double workspace_scale_;
  
  // ROS2 接口
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr command_pub_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr force_feedback_pub_;
  rclcpp::Subscription<std_msgs::msg::Float64MultiArray>::SharedPtr falcon_position_sub_;
  rclcpp::Subscription<std_msgs::msg::Float64MultiArray>::SharedPtr feedback_sub_;
  rclcpp::TimerBase::SharedPtr timer_;
  
  // 状态
  std::array<double, 3> last_position_{0, 0, 0};
  std::array<double, 3> feedback_force_{0, 0, 0};
  rclcpp::Time last_update_time_;
  bool position_initialized_{false};
};

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<DualLeaderFalconNode>());
  rclcpp::shutdown();
  return 0;
}