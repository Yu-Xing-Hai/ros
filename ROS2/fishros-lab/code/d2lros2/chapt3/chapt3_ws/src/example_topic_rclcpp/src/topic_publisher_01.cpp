#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class TopicPublisher01 : public rclcpp::Node {
private:
	//Declare one topic publisher
    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr command_publisher_;

	//Declare one timer pointer
	rclcpp::TimerBase::SharedPtr timer_;

	void timer_callback() {
		//Create massages
		std_msgs::msg::String message;
		message.data = "forward";

		//Log print
		RCLCPP_INFO(this->get_logger(), "Publishing: '%s'", message.data.c_str());

		//Publish the message
		command_publisher_->publish(message);
	}
public:
	TopicPublisher01(std::string name) : Node(name) {
		RCLCPP_INFO(this->get_logger(), "%s node has started!", name.c_str());
		
		//Create the publisher
		command_publisher_ = this->create_publisher<std_msgs::msg::String>("command", 10);

		//Create timer,the cycle is 500ms
		timer_ = this->create_wall_timer(std::chrono::milliseconds(500), std::bind(&TopicPublisher01::timer_callback, this));
	}
};

int main(int argc, char** argv) {
	rclcpp::init(argc, argv);

	auto node = std::make_shared<TopicPublisher01>("topic_publisher_01");

	rclcpp::spin(node);

	rclcpp::shutdown();

	return 0;
}
