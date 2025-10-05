#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/srv/add_two_ints.hpp"

class ServiceClient01 : public rclcpp::Node {
private:
    // Declear one client
    rclcpp::Client<example_interfaces::srv::AddTwoInts>::SharedPtr add_ints_client_;  //Client Class

    //CallBack function
    void result_callback_(
        rclcpp::Client<example_interfaces::srv::AddTwoInts>::SharedFuture result_future
    ) {
        auto response = result_future.get();
        RCLCPP_INFO(this->get_logger(), "Caculating result: %ld", response->sum);
    }

public:
    ServiceClient01(std::string name) : Node(name) {
        RCLCPP_INFO(this->get_logger(), "Node has launched: %s", name.c_str());

        //Create client
        add_ints_client_ =  this->create_client<example_interfaces::srv::AddTwoInts>("add_two_ints_srv_StellarAbyss");
    }

    void send_request(int a, int b) {
        RCLCPP_INFO(this->get_logger(), "Caculate %d + %d", a, b);

        //Wait for service launching
        while(!add_ints_client_->wait_for_service(std::chrono::seconds(1))) {  //wait_for_service: true--launching; false--not launching
            //Chacking rclcpp's status when waiting
            if(!rclcpp::ok()) {
                RCLCPP_INFO(this->get_logger(), "Being interrupted when waiting for service.....");
                return;
            }
            RCLCPP_INFO(this->get_logger(), "Waiting for service");
        }

        //Create request
        auto request = std::make_shared<example_interfaces::srv::AddTwoInts_Request>();
        request->a = a;
        request->b = b;

        //Send ths sync request, wait for response, when return, call CallBack function
        add_ints_client_->async_send_request(request, std::bind(&ServiceClient01::result_callback_, this, std::placeholders::_1));
    }
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    auto node = std::make_shared<ServiceClient01>("service_client_01");

    node->send_request(5, 6);

    rclcpp::spin(node);
    rclcpp::shutdown();
    
    return 0;
}