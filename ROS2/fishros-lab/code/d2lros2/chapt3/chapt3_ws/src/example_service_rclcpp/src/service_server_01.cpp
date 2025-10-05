#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/srv/add_two_ints.hpp"

class ServiceServer01 : public rclcpp::Node {
private:
    // Declear one service
    rclcpp::Service<example_interfaces::srv::AddTwoInts>::SharedPtr add_ints_server_;

    //Recived and process function
    void handle_add_two_ints (
        const std::shared_ptr<example_interfaces::srv::AddTwoInts::Request> request,
        std::shared_ptr<example_interfaces::srv::AddTwoInts::Response> response
    ) {
        RCLCPP_INFO(this->get_logger(), "Recived a: %ld b: %ld", request->a, request->b);
        response->sum = request->a + request->b;
    }
    
public:
    ServiceServer01(std::string name) : Node(name) {
        //RCLCPP_INFO() 类似于 printf 函数，用于在节点运行时向控制台输出格式化信息（如状态提示、变量值等）
        //this->get_logger() 获取当前节点的日志记录器对象，用于标识日志来源（例如节点名称）
        //可使用this->get_logger().info()，但优先推荐使用​RCLCPP_INFO​​,功能更全，适合需要条件控制的日志场景
        RCLCPP_INFO(this->get_logger(), "Node is launching: %s", name.c_str());

        // Create service
        add_ints_server_ = 
        this->create_service<example_interfaces::srv::AddTwoInts>(
            "add_two_ints_srv_StellarAbyss",
            [this](
                const std::shared_ptr<example_interfaces::srv::AddTwoInts::Request> req,
                std::shared_ptr<example_interfaces::srv::AddTwoInts::Response> res
            ) {  //Catch the pointer of 'this'
                this->handle_add_two_ints(req, res);
            }
            // std::bind(&ServiceServer01::handle_add_two_ints, this, std::placeholders::_1, std::placeholders::_2)
        );
    }
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    auto node = std::make_shared<ServiceServer01>("service_server_01");
    rclcpp::spin(node);
    rclcpp::shutdown();

    return 0;
}