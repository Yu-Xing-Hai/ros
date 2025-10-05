#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class TopicSubscribe01 : public rclcpp::Node {
private:
    //Declare one subscriber
    rclcpp::Subscription<std_msgs::msg::String>::SharedPtr command_subscribe_;

    //Callback function of accept the topic's data
    void command_callback(const std_msgs::msg::String::SharedPtr msg) {
        double speed = 0.0f;
        if(msg->data == "forward") {
            speed = 0.2f;
        }
        RCLCPP_INFO(this->get_logger(), "Accept the [%s] command, sending speed %f", msg->data.c_str(), speed);
    }

public:
    TopicSubscribe01(std::string name) : Node(name) {
        RCLCPP_INFO(this->get_logger(), "I am %s.", name.c_str());

        //Create one subscriber to subscribe topic
        command_subscribe_ = this->create_subscription<std_msgs::msg::String>(
            "command", 10, std::bind(&TopicSubscribe01::command_callback, this, std::placeholders::_1)
        );
    }
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);

    auto node = std::make_shared<TopicSubscribe01>("topic_subscribe_01");

    rclcpp::spin(node);

    rclcpp::shutdown();

    return 0;
}