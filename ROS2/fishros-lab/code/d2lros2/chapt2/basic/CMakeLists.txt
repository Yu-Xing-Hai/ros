cmake_minimum_required(VERSION 3.22)

project(first_node)

find_package(rclcpp REQUIRED)

#add_executable - build the executable file by *.cpp file
add_executable(first_node first_ros2_node.cpp)

#target_link_libraries - add the dynamic link lib to project file, like the parameter '-l' in g++
target_link_libraries(first_node rclcpp::rclcpp)