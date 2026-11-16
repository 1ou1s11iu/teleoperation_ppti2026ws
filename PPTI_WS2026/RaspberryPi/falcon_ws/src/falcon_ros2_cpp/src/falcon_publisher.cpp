// #include <rclcpp/rclcpp.hpp>
// #include <geometry_msgs/msg/point.hpp>
// #include <geometry_msgs/msg/vector3.hpp>
// #include <falcon/core/FalconDevice.h>
// #include <falcon/firmware/FalconFirmwareNovintSDK.h>
// #include <falcon/kinematic/FalconKinematicStamper.h>
// #include <falcon/grip/FalconGripFourButton.h>

// class FalconPublisher : public rclcpp::Node
// {
// public:
//     FalconPublisher() : Node("falcon_publisher")
//     {
//         position_pub_ = this->create_publisher<geometry_msgs::msg::Point>("/falcon1/position", 10);
        
//         force_sub_ = this->create_subscription<geometry_msgs::msg::Vector3>(
//             "/falcon1/force_feedback", 10,
//             std::bind(&FalconPublisher::force_callback, this, std::placeholders::_1));
        
//         timer_ = this->create_wall_timer(
//             std::chrono::milliseconds(10),
//             std::bind(&FalconPublisher::timer_callback, this));
        
//         if(!initFalcon()) {
//             RCLCPP_ERROR(this->get_logger(), "Failed to initialize Falcon");
//             rclcpp::shutdown();
//         }
        
//         current_force_ = {0.0, 0.0, 0.0};
        
//         RCLCPP_INFO(this->get_logger(), "Falcon publisher started");
//     }

// private:
//     bool initFalcon()
//     {
//         device_ = std::make_shared<libnifalcon::FalconDevice>();
        
//         if(!device_->open(0)) {
//             RCLCPP_ERROR(this->get_logger(), "Cannot open Falcon device");
//             return false;
//         }
        
//         device_->setFalconFirmware<libnifalcon::FalconFirmwareNovintSDK>();
//         if(!device_->isFirmwareLoaded()) {
//             RCLCPP_INFO(this->get_logger(), "Loading firmware...");
//             for(int i = 0; i < 10; ++i) {
//                 if(device_->getFalconFirmware()->loadFirmware()) {
//                     RCLCPP_INFO(this->get_logger(), "Firmware loaded");
//                     break;
//                 }
//             }
//         }
        
//         if(!device_->isFirmwareLoaded()) {
//             RCLCPP_ERROR(this->get_logger(), "Could not load firmware");
//             return false;
//         }
        
//         device_->setFalconKinematic<libnifalcon::FalconKinematicStamper>();
//         device_->setFalconGrip<libnifalcon::FalconGripFourButton>();
        
//         return true;
//     }

//     void force_callback(const geometry_msgs::msg::Vector3::SharedPtr msg)
//     {
//         current_force_[0] = msg->x;
//         current_force_[1] = msg->y;
//         current_force_[2] = msg->z;
//     }

//     void timer_callback()
//     {
//         if(device_->runIOLoop()) {
//             std::array<double, 3> pos = device_->getPosition();
//             auto pos_msg = geometry_msgs::msg::Point();
//             pos_msg.x = pos[0];
//             pos_msg.y = pos[1];
//             pos_msg.z = pos[2];
//             position_pub_->publish(pos_msg);
            
//             device_->setForce(current_force_);
//         }
//     }

//     rclcpp::Publisher<geometry_msgs::msg::Point>::SharedPtr position_pub_;
//     rclcpp::Subscription<geometry_msgs::msg::Vector3>::SharedPtr force_sub_;
//     rclcpp::TimerBase::SharedPtr timer_;
//     std::shared_ptr<libnifalcon::FalconDevice> device_;
//     std::array<double, 3> current_force_;
// };

// int main(int argc, char * argv[])
// {
//     rclcpp::init(argc, argv);
//     rclcpp::spin(std::make_shared<FalconPublisher>());
//     rclcpp::shutdown();
//     return 0;
// }

#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/point.hpp>
#include <geometry_msgs/msg/point_stamped.hpp>
#include <geometry_msgs/msg/vector3.hpp>
#include <falcon/core/FalconDevice.h>
#include <falcon/firmware/FalconFirmwareNovintSDK.h>
#include <falcon/kinematic/FalconKinematicStamper.h>
#include <falcon/grip/FalconGripFourButton.h>

class FalconPublisher : public rclcpp::Node
{
public:
    FalconPublisher() : Node("falcon_publisher")
    {
        // 使用 PointStamped 带时间戳的消息
        position_pub_ = this->create_publisher<geometry_msgs::msg::PointStamped>("/falcon1/position_stamped", 10);
        point_pub_ = this->create_publisher<geometry_msgs::msg::Point>("/falcon1/position", 10);
        
        force_sub_ = this->create_subscription<geometry_msgs::msg::Vector3>(
            "/falcon1/force_feedback", 10,
            std::bind(&FalconPublisher::force_callback, this, std::placeholders::_1));
        
        timer_ = this->create_wall_timer(
            std::chrono::milliseconds(10),
            std::bind(&FalconPublisher::timer_callback, this));
        
        if(!initFalcon()) {
            RCLCPP_ERROR(this->get_logger(), "Failed to initialize Falcon");
            rclcpp::shutdown();
        }
        
        current_force_ = {0.0, 0.0, 0.0};
        
        RCLCPP_INFO(this->get_logger(), "Falcon publisher started with timestamp");
    }

private:
    bool initFalcon()
    {
        device_ = std::make_shared<libnifalcon::FalconDevice>();
        
        if(!device_->open(0)) {
            RCLCPP_ERROR(this->get_logger(), "Cannot open Falcon device");
            return false;
        }
        
        device_->setFalconFirmware<libnifalcon::FalconFirmwareNovintSDK>();
        if(!device_->isFirmwareLoaded()) {
            RCLCPP_INFO(this->get_logger(), "Loading firmware...");
            for(int i = 0; i < 10; ++i) {
                if(device_->getFalconFirmware()->loadFirmware()) {
                    RCLCPP_INFO(this->get_logger(), "Firmware loaded");
                    break;
                }
            }
        }
        
        if(!device_->isFirmwareLoaded()) {
            RCLCPP_ERROR(this->get_logger(), "Could not load firmware");
            return false;
        }
        
        device_->setFalconKinematic<libnifalcon::FalconKinematicStamper>();
        device_->setFalconGrip<libnifalcon::FalconGripFourButton>();
        
        return true;
    }

    void force_callback(const geometry_msgs::msg::Vector3::SharedPtr msg)
    {
        current_force_[0] = msg->x;
        current_force_[1] = msg->y;
        current_force_[2] = msg->z;
    }

    void timer_callback()
    {
        if(device_->runIOLoop()) {
            std::array<double, 3> pos = device_->getPosition();
            
            // 使用 PointStamped 并添加时间戳
            auto pos_msg = geometry_msgs::msg::PointStamped();
            pos_msg.header.stamp = this->now();  // 记录发送时间
            pos_msg.header.frame_id = "falcon1";
            pos_msg.point.x = pos[0];
            pos_msg.point.y = pos[1];
            pos_msg.point.z = pos[2];
            
            position_pub_->publish(pos_msg);
            point_pub_->publish(pos_msg.point);
            
            device_->setForce(current_force_);
        }
    }

    rclcpp::Publisher<geometry_msgs::msg::PointStamped>::SharedPtr position_pub_;
    rclcpp::Publisher<geometry_msgs::msg::Point>::SharedPtr point_pub_;
    rclcpp::Subscription<geometry_msgs::msg::Vector3>::SharedPtr force_sub_;
    rclcpp::TimerBase::SharedPtr timer_;
    std::shared_ptr<libnifalcon::FalconDevice> device_;
    std::array<double, 3> current_force_;
};

int main(int argc, char * argv[])
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<FalconPublisher>());
    rclcpp::shutdown();
    return 0;
}