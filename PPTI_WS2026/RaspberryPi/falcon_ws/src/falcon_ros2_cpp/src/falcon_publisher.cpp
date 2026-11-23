#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <mutex>
#include <thread>

#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/point.hpp>
#include <geometry_msgs/msg/point_stamped.hpp>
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
      current_force_{0.0, 0.0, 0.0},
      last_force_time_(std::chrono::steady_clock::now())
    {
        // Keep depth=1 (RELIABLE) for lowest latency without stale queued packets
        auto qos = rclcpp::QoS(rclcpp::KeepLast(1)).reliable();

        position_pub_ = this->create_publisher<geometry_msgs::msg::PointStamped>(
            "/falcon1/position_stamped", qos);
        point_pub_ = this->create_publisher<geometry_msgs::msg::Point>(
            "/falcon1/position", qos);
        buttons_pub_ = this->create_publisher<std_msgs::msg::Int32>(
            "/falcon1/buttons", qos);

        force_sub_ = this->create_subscription<geometry_msgs::msg::Vector3>(
            "/falcon1/force_feedback", qos,
            std::bind(&FalconPublisher::force_callback, this, std::placeholders::_1));

        if (!initFalcon()) {
            RCLCPP_ERROR(this->get_logger(), "Failed to initialize Falcon");
            return;
        }

        // Start dedicated 1 kHz haptic I/O thread
        running_.store(true);
        io_thread_ = std::thread(&FalconPublisher::hapticLoop, this);

        RCLCPP_INFO(this->get_logger(), "Falcon 1 kHz publisher started.");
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
        constexpr auto kPeriod = std::chrono::microseconds(1000);       // 1 kHz target
        constexpr auto kForceTimeout = std::chrono::milliseconds(100);  // Watchdog timeout

        auto rate_window_start = Clock::now();
        uint64_t loop_count = 0;

        while (running_.load() && rclcpp::ok()) {
            auto cycle_start = Clock::now();

            // Copy latest force safely; zero it if controller timed out
            std::array<double, 3> cmd_force{0.0, 0.0, 0.0};
            {
                std::lock_guard<std::mutex> lock(force_mutex_);
                if ((cycle_start - last_force_time_) <= kForceTimeout) {
                    cmd_force = current_force_;
                }
            }

            device_->setForce(cmd_force);

            if (device_->runIOLoop()) {
                std::array<double, 3> pos = device_->getPosition();

                auto pos_msg = geometry_msgs::msg::PointStamped();
                pos_msg.header.stamp = this->now();
                pos_msg.header.frame_id = "falcon1";
                pos_msg.point.x = pos[0];
                pos_msg.point.y = pos[1];
                pos_msg.point.z = pos[2];

                position_pub_->publish(pos_msg);
                point_pub_->publish(pos_msg.point);

                auto btn_msg = std_msgs::msg::Int32();
                btn_msg.data = static_cast<int32_t>(
                    device_->getFalconGrip()->getDigitalInputs());
                buttons_pub_->publish(btn_msg);

                ++loop_count;
            }

            // Log measured frequency every 5 seconds
            auto now = Clock::now();
            double elapsed_s = std::chrono::duration<double>(now - rate_window_start).count();
            if (elapsed_s >= 5.0) {
                double hz = static_cast<double>(loop_count) / elapsed_s;
                RCLCPP_INFO(this->get_logger(), "Falcon I/O loop rate: %.1f Hz", hz);
                loop_count = 0;
                rate_window_start = now;
            }

            // Pace to <= 1 kHz if USB returned faster than 1 ms
            auto next_tick = cycle_start + kPeriod;
            if (Clock::now() < next_tick) {
                std::this_thread::sleep_until(next_tick);
            }
        }
    }

    rclcpp::Publisher<geometry_msgs::msg::PointStamped>::SharedPtr position_pub_;
    rclcpp::Publisher<geometry_msgs::msg::Point>::SharedPtr point_pub_;
    rclcpp::Publisher<std_msgs::msg::Int32>::SharedPtr buttons_pub_;
    rclcpp::Subscription<geometry_msgs::msg::Vector3>::SharedPtr force_sub_;

    std::shared_ptr<libnifalcon::FalconDevice> device_;
    std::atomic<bool> running_;
    std::thread io_thread_;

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
