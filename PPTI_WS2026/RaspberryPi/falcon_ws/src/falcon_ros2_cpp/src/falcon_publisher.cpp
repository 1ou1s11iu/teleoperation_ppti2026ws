#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <mutex>
#include <thread>

#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/point.hpp>
#include <geometry_msgs/msg/vector3.hpp>
#include <std_msgs/msg/int32.hpp>

#include <falcon/core/FalconDevice.h>
#include <falcon/firmware/FalconFirmwareNovintSDK.h>
#include <falcon/util/FalconFirmwareBinaryNvent.h>
#include <falcon/kinematic/FalconKinematicStamper.h>
#include <falcon/grip/FalconGripFourButton.h>

class FalconPublisher : public rclcpp::Node
{
public:
    FalconPublisher()
    : Node("falcon_publisher"),
      running_(false),
      last_buttons_(-1),
      current_force_{0.0, 0.0, 0.0},
      last_force_time_(std::chrono::steady_clock::now())
    {
        // High-rate 1 kHz streams use BEST_EFFORT (depth=1) for minimal DDS latency
        auto qos_haptic = rclcpp::QoS(rclcpp::KeepLast(1)).best_effort();
        // Clutch buttons stay RELIABLE so button press/release events are never dropped
        auto qos_buttons = rclcpp::QoS(rclcpp::KeepLast(10)).reliable();

        point_pub_ = this->create_publisher<geometry_msgs::msg::Point>(
            "/falcon1/position", qos_haptic);
        buttons_pub_ = this->create_publisher<std_msgs::msg::Int32>(
            "/falcon1/buttons", qos_buttons);

        force_sub_ = this->create_subscription<geometry_msgs::msg::Vector3>(
            "/falcon1/force_feedback", qos_haptic,
            std::bind(&FalconPublisher::force_callback, this, std::placeholders::_1));

        if (!initFalcon()) {
            RCLCPP_ERROR(this->get_logger(), "Failed to initialize Falcon");
            return;
        }

        // Start dedicated hardware-paced 1 kHz haptic I/O thread
        running_.store(true);
        io_thread_ = std::thread(&FalconPublisher::hapticLoop, this);

        RCLCPP_INFO(this->get_logger(), "Falcon 1 kHz publisher started (BEST_EFFORT pos/force, hardware-paced USB).");
    }

    ~FalconPublisher() override
    {
        stop();
    }

    bool isInitialized() const
    {
        return running_.load();
    }

    void stop()
    {
        if (running_.exchange(false)) {
            if (io_thread_.joinable()) {
                io_thread_.join();
            }
        }
        if (device_ && device_->isOpen()) {
            // Always zero motor forces before closing USB
            device_->setForce({0.0, 0.0, 0.0});
            device_->runIOLoop();
            device_->close();
            RCLCPP_INFO(this->get_logger(), "Falcon closed cleanly (forces zeroed).");
        }
    }

private:
    bool initFalcon()
    {
        device_ = std::make_shared<libnifalcon::FalconDevice>();

        if (!device_->open(0)) {
            RCLCPP_ERROR(this->get_logger(), "Cannot open Falcon device");
            return false;
        }

        device_->setFalconFirmware<libnifalcon::FalconFirmwareNovintSDK>();
        if (!device_->isFirmwareLoaded()) {
            RCLCPP_INFO(this->get_logger(), "Loading firmware...");
            for (int i = 0; i < 10; ++i) {
                if (device_->getFalconFirmware()->loadFirmware(
                        true,
                        libnifalcon::NOVINT_FALCON_NVENT_FIRMWARE_SIZE,
                        const_cast<uint8_t*>(libnifalcon::NOVINT_FALCON_NVENT_FIRMWARE)))
                {
                    RCLCPP_INFO(this->get_logger(), "Firmware loaded");
                    break;
                }
            }
        }

        if (!device_->isFirmwareLoaded()) {
            RCLCPP_ERROR(this->get_logger(), "Could not load firmware");
            return false;
        }

        device_->setFalconKinematic<libnifalcon::FalconKinematicStamper>();
        device_->setFalconGrip<libnifalcon::FalconGripFourButton>();

        return true;
    }

    void force_callback(const geometry_msgs::msg::Vector3::SharedPtr msg)
    {
        // Hard driver-level safety clamp [N]
        constexpr double kHardMaxForce = 5.0;
        std::lock_guard<std::mutex> lock(force_mutex_);
        current_force_[0] = std::clamp(msg->x, -kHardMaxForce, kHardMaxForce);
        current_force_[1] = std::clamp(msg->y, -kHardMaxForce, kHardMaxForce);
        current_force_[2] = std::clamp(msg->z, -kHardMaxForce, kHardMaxForce);
        last_force_time_ = std::chrono::steady_clock::now();
    }

    void hapticLoop()
    {
        using Clock = std::chrono::steady_clock;
        constexpr auto kForceTimeout = std::chrono::milliseconds(100);  // Watchdog timeout

        auto rate_window_start = Clock::now();
        uint64_t loop_count = 0;

        while (running_.load() && rclcpp::ok()) {
            auto now = Clock::now();

            // Copy latest force safely; zero it if controller timed out
            std::array<double, 3> cmd_force{0.0, 0.0, 0.0};
            {
                std::lock_guard<std::mutex> lock(force_mutex_);
                if ((now - last_force_time_) <= kForceTimeout) {
                    cmd_force = current_force_;
                }
            }

            device_->setForce(cmd_force);

            // Hardware-paced: runIOLoop() blocks on the Falcon's 1.000 ms USB frame clock
            if (device_->runIOLoop()) {
                std::array<double, 3> pos = device_->getPosition();

                geometry_msgs::msg::Point pt_msg;
                pt_msg.x = pos[0];
                pt_msg.y = pos[1];
                pt_msg.z = pos[2];
                point_pub_->publish(pt_msg);

                // Publish buttons only on state change + 10 Hz heartbeat
                int32_t btns = static_cast<int32_t>(
                    device_->getFalconGrip()->getDigitalInputs());
                if (btns != last_buttons_ || (loop_count % 100 == 0)) {
                    std_msgs::msg::Int32 btn_msg;
                    btn_msg.data = btns;
                    buttons_pub_->publish(btn_msg);
                    last_buttons_ = btns;
                }

                ++loop_count;
            }

            // Log measured frequency every 5 seconds
            double elapsed_s = std::chrono::duration<double>(Clock::now() - rate_window_start).count();
            if (elapsed_s >= 5.0) {
                double hz = static_cast<double>(loop_count) / elapsed_s;
                RCLCPP_INFO(this->get_logger(), "Falcon I/O loop rate: %.1f Hz", hz);
                loop_count = 0;
                rate_window_start = Clock::now();
            }
        }
    }

    rclcpp::Publisher<geometry_msgs::msg::Point>::SharedPtr point_pub_;
    rclcpp::Publisher<std_msgs::msg::Int32>::SharedPtr buttons_pub_;
    rclcpp::Subscription<geometry_msgs::msg::Vector3>::SharedPtr force_sub_;

    std::shared_ptr<libnifalcon::FalconDevice> device_;
    std::atomic<bool> running_;
    std::thread io_thread_;
    int32_t last_buttons_;

    std::mutex force_mutex_;
    std::array<double, 3> current_force_;
    std::chrono::steady_clock::time_point last_force_time_;
};

int main(int argc, char * argv[])
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<FalconPublisher>();
    if (node->isInitialized()) {
        rclcpp::spin(node);
    }
    node->stop();
    rclcpp::shutdown();
    return 0;
}
