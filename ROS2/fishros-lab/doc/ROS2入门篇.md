#  一、ROS的简要介绍
- ROS本身并不是一个操作系统，而是可以安装在现在已有的操作系统上（Linux、Windows、Mac）上的软件库和工具集
- ROS的出现动机
  - 机器人行为拆解——感知、决策、控制
    - 感知部分有：激光雷达、深度相机、IMU、里程计、碰撞感知、建图
    - 决策部分有：路径规划（navigation）算法、定位算法
    - 控制部分有：轮子驱动
  - 如果想要整个机器人可以跑起来，那么必须要有一个东西将上面的几个部分合理的连接到一起，这个东西就是ROS
## 1.1  ROS与ROS2的对比
- ![对比图](Projects/ROS/ROS2/fishros-lab/doc/images/image-1.png)
- ROS的问题
  - 不稳定
    - 所有通信的建立需要经过主节点`Ros Master`![alt text](Projects/ROS/ROS2/fishros-lab/doc/images/image.png)
  - 通信基于TCP实现，实时性差、系统开销大
  - 对Python3支持不友好，需要重新编译
  - 消息机制不兼容
  - 没有加密机制、安全性不高
## 1.2  ROS2系统架构
- ![架构图](Projects/ROS/ROS2/fishros-lab/doc/images/image-2.png)
- ![API的实现层级](Projects/ROS/ROS2/fishros-lab/doc/images/image-3.png)
- DDS实现层(Data Distribution Service)
  - 作用
    - 对不常见的DDS接口进行再次封装，使其保持统一性，为DDS抽象层提供统一的API
- 抽象DDS层
  - 作用
    - 这一层将DDS实现层进一步的封装，使得DDS更容易使用。原因在于DDS需要大量的设置和配置（分区，主题名称，发现模式，消息创建,...），这些设置都是在ROS2的抽象层中完成的
- ROS2客户端库RCL
  - 作用
    - RCL（ROS Client Library）ROS客户端库，其实就是ROS的一种API，提供了对ROS话题、服务、参数、Action等接口
  - 类型
    - Python语言提供了rclpy来操作ROS2的节点话题服务等，而C++则使用rclcpp提供API操作ROS2的节点话题和服务等
      - 后面我们使用Python和C++来编写ROS2节点实现通讯等功能时，我们就会引入rclpy和rclcpp的库
  - 层级图![API的实现层级](Projects/ROS/ROS2/fishros-lab/doc/images/image-3.png)
    - 最下面的是第三方的DDS
    - rmw（中间件接口）层是对各家DDS的抽象层
    - 基于rmw实现了rclc
    - 有了rclc，我们就可以实现各个语言的库，大家都知道C语言是各个语言的鼻祖（汇编除外）**所以基于rclc，ROS2官方实现了rclpy和rclcpp**
    - 基于rclpy和rclcpp我们就可以实现上层的应用
- 应用层
  - 应用层就是我们写代码以及ROS2开发的各种常用的机器人相关开发工具所在的层
## 1.3  ROS2中间件DDS架构
- DDS通信模型
  - DDS的参与者(Participant)通过发布和订阅主题数据进行通信![alt text](Projects/ROS/ROS2/fishros-lab/doc/images/image-4.png)
  - DDS的应用层通过DDS进行数据订阅发布，DDS通过传输层进行数据的收发![alt text](Projects/ROS/ROS2/fishros-lab/doc/images/image-5.png)
# 二、ROS2入门
## 2.1  节点介绍
- 定义
	- ROS2中每一个节点只负责一个单独的模块化功能（比如一个节点负责控制车轮转动，一个节点负责从激光雷达获取数据、一个节点负责处理激光雷达的数据、一个节点负责定位等等）
- 节点间的交互
	- 通信方式分类
		- 话题-topics
		- 服务-services
		- 动作-action
		- 参数-parameters![[Pasted image 20250523152959.png]]
- 启动一个节点
	- `ros2 run <package_name> <executable_name>`
		- `ros2 run 包名字 可执行文件名字`
	- 样例：`ros2 run turtlesim turtlesim_node`
- 命令行中查看节点信息
	- `ros2 node list`
## 2.2  ROS 2工作空间、功能包、节点
- 常见项目架构![[Pasted image 20250607190251.png]]
- 工作空间
	- 工作空间是项目的顶层容器，用于管理多个功能包及其依赖关系。  
	- 核心目录​​
		- ​**​`src/`​**​：存放所有功能包源码（唯一需手动维护的目录）
		- ​**​`build/`​**​：存储编译中间文件（`colcon build`自动生成）
		- ​**​`install/`​**​：存放可执行文件、库和环境配置（`setup.bash`激活后使用）
		- ​**​`log/`​**​：编译和运行日志（调试用）
	- 关键操作
		- ![[Pasted image 20250607191136.png]]
- 功能包
	- 功能包是模块化开发的基本单元，每个包实现特定功能（如传感器驱动、导航算法）
	- 必需文件
		- 如图![[Pasted image 20250607191316.png]]
	- **可选目录​**​
		- ​**​`launch/`​**​：启动文件（`.launch.py`），用于批量启动节点
		- ​**​`msg/`​**​, ​**​`srv/`​**​：自定义接口（ROS2通信的数据结构）
		- ​**​`config/`​**​：参数文件（`.yaml`），动态配置节点行为
		- ​**​`test/`​**​：单元测试代码
	- 关键操作![[Pasted image 20250607191518.png]]
		- 构建功能包：`colcon build --packages-select my_package`
- 节点
	- 节点是功能包内的可执行单元，每个节点独立运行一个特定任务（如控制电机、处理图像）。  
	- 实现方式​
		- ​**​C++节点​**​：存放在`src/`目录（如`cpp_node.cpp`），需在`CMakeLists.txt`中声明可执行文件
		- ​**​Python节点​**​：存放在包同名目录（如`my_package/py_node.py`），需在`setup.py`中注册入口
## 2.3  ROS2构建工具——Colcon
### 2.3.1  Colcon入门
- 定义
	- colcon其实是一个功能包构建工具
- 功能
	- 编译代码
- 安装
### 2.3.2  Colcon进阶
- 构建系统与构建工具
	- 构建系统
		- 功能
			- 只针对一个单独的包进行构建
		- ROS中用到的构建系统
			- CMake、ament_cmake、Python setuptools
	- 构建工具
		- 功能
			- **重点在于按照依赖关系依次调用构建系统完成一系列功能包的构建**
		- ROS中用到的构建工具
			- colcon、catkin_make
## 2.4  编写节点
- 编写ROS2节点代码的一般步骤
```
1. 导入库文件
2. 初始化客户端库
3. 新建节点
4. spin循环节点
5. 关闭客户端库
```
### 2.4.1 使用RCLCPP编写节点 
- 节点需要存在于功能包当中、功能包需要存在于工作空间当中。所以我们要想创建节点，就要先创建一个工作空间，再创建功能包
### 2.4.2  使用RCLPY编写节点
- 编写ROS2节点的一般步骤
## 2.5  ROS2节点发现与多机通信
- 介绍在没有ROSMASTER的情况下，ROS2如何实现互相发现【讲解ROS2的DOMAIN_ID概念】
### 2.5.1  概述
- ROS2用于通讯的默认中间件是DDS。
- 在DDS中，不同逻辑网络共享物理网络的主要机制称为Domain_ID。
- 同一域上的ROS2节点可以自由地相互发现并发送消息，而不同域上的ROS2节点则不能。
- 所有ROS2节点默认使用域ID为0。
- 为了避免在同一网络上运行ROS2的不同计算机组之间互相干扰，应为每组设置不同的域ID
### 2.5.2  特定平台的约束
- 为了实现最大的兼容性，在选择域账号时应遵循一些特定于平台的附加约束。特别是，最好避免在操作系统的 临时端口范围 中分配域ID。这避免了ROS 2节点使用的端口与计算机上的其他网络服务之间可能的冲突
### 2.5.3  参与者约束
- 对于计算机上运行的每个ROS 2进程，将创建一个DDS "participant" 。
- **由于每个DDS参与者占用计算机上的两个端口**，因此在一台计算机上运行120个以上的ROS 2进程可能会溢出到其他域ID或临时端口
# 三、ROS2进阶
## 3.1  面向对象编程思想
### 3.1.1  OOP介绍
- 三种编程思想
	- 面向过程编程思想。缩写：POP
	- 面向对象编程思想。缩写：OOP
	- 函数式思想。缩写：FP
## 3.2  回调函数介绍
- 定义
	- 回调函数(Callback Function)是指通过函数指针、函数对象或Lambda表达式传递给另一个函数的代码逻辑
	- 在特定事件（如数据到达、定时触发或服务请求）发生时被自动调用。
	- 其**核心特点是被动触发**——由系统或框架在满足条件时自动执行，而非开发者手动调用
- 关键特性
	- 传递方式
		- 作为参数传递给其他函数
	- 触发时机
		- 由外部事件自动触发
	- 执行模式
		- 异步执行，不阻塞主程序流程
- 回调函数在ROS 2中的核心应用
	- ROS 2 作为分布式机器人框架，其通信机制重度依赖回调函数处理异步事件
	- 三大典型场景
		- 话题订阅![[Pasted image 20250609130532.png]]
			- 作用：当话题 `/camera/image` 有新消息时，自动触发 `image_callback` 处理数据
			- 优势：消息到达即处理，无需轮询检查（节省 CPU 资源）
		- 服务处理![[Pasted image 20250609130631.png]]
			- 作用：客户端请求 `add_two_ints` 服务时，自动调用 `add_callback` 处理请求并返回响应
			- 优势​：服务端可同时处理多个请求，避免串行阻塞
		- 定时任务![[Pasted image 20250609130741.png]]
			- 作用：按固定周期执行任务（如控制循环、状态检测）
			- 优势：精准控制执行频率，替代低效的 `while` 循环
- 总结
	- 回调函数是 ​**​ROS 2 异步架构的基石​**​，通过事件驱动机制实现高效资源利用和实时响应
# 四、ROS2节点通信之话题与服务
## 4.1  基础篇
### 4.1.1  从底层理解通信
- 通信的目的
	- 通信的目的是在计算机系统中实现不同组件、进程或设备之间的信息和数据传递。
	- 通过通信，各个实体可以共享信息、协调行动并实现协同工作。
	- 在计算机领域，通信是构建分布式系统、网络和协议的基础
- 通信原理
	- 通信协议
		- 定义了数据格式、传输方式、错误检测等规则
	- 通信方式
		- 涉及不同通信介质和技术
- 通信方式
	- 基于TCP\UDP的网络通信
	- 基于共享内存的进程间通行(IPC)
		- 在Linux命令行中，可以使用`ipcs`和`ipcrm`命令来管理共享内存段
### 4.1.2  通信中间件之ZeroMQ(Zero Message Queue)
- ZeroMQ非常的轻量，也就是小巧，占用资源少
- ZeroMQ提供了各种（如进程内、进程间、TCP 和多播）消息传输的套接字
## 4.2  入门篇
### 4.2.1  ROS2话题入门
>话题是ROS2中最常用的通信方式之一，话题通信采取的是订阅发布模型
- 订阅发布模型
	- 一个节点发布数据到某个话题上，其他节点可通过订阅话题获取到数据![[Pasted image 20250526135913.png]]
	- 模型泛化：ROS2话题通信其实还可以是`1对n`,`n对1`,`n对n`的![[Pasted image 20250526140001.png]]
	- ROS2节点还可以订阅自身发布的话题![[Pasted image 20250526140038.png]]
- 消息接口
	- 为了方便发送者和接收者进行数据的交换，ROS2帮我们在数据传递时做好了消息的序列化和反序列化
	- ROS2的消息序列化与反序列化通信可以做到跨编程语言、跨平台和跨设备之间【得益于定义消息接口文件】
		- 以跨语言为例
			- 当我们定义好消息接口后，ROS2会根据消息接口内容生成不同语言的接口类，在不同编程语言中调用相同的类即可实现无感的消息序列化和反序列化
	- **同一个话题，所有的发布者和接收者必须使用相同消息接口**
- ROS2话题工具
	- GUI工具
		- RQT工具之rqt_graph【重要】
			- 可以通过`rqt_graph`命令看到节点和节点之间的数据关系
	- CLI工具
		- `ros2 topic ......`
		- `ros2 node ......`
### 4.2.2  话题之RCLCPP实现
>使用ROS2的RCLCPP客户端库来实现话题通信
>创建对象：
>	控制节点（话题发布者）、被控节点（订阅者）
- 控制节点
	- 创建
		- 创建一个话题发布者
			- 调用node的成员函数`create_publisher`并传入对应参数即可
				- 至少需要传入消息类型（msgT）、话题名称（topic_name）和 服务指令（qos）
			- 导入消息接口
				- 消息接口是ROS2通信时必须的一部分，通过消息接口ROS2才能完成消息的序列化和反序列化![[Pasted image 20250526152702.png]]
	- 话题发布者功能
		- 发布控制命令话题
	- 接口类型
		- 字符串
	- 运行
		- 控制节点利用话题发布者发布控制命令(前进、后退、左转、右转、停止)
- 被控节点
	- 创建
		- 创建一个订阅者
	- 订阅者功能
		- 订阅控制命令
	- 运行
		- 收到控制命令后根据命令内容答应对应速度
- 模型![[Pasted image 20250526142746 1.png]]
### 4.2.3  话题之RCLPY实现
>使用ROS2的RCLPY客户端库来实现话题通信
>创建对象：
>	控制节点（话题发布者）、被控节点（订阅者）
- 第一版：定义控制节点与被控节点
```Python
#!/usr/bin/env python3
# `#!` 称为Shebang符号，是Unix/Linux系统的特殊标记
# `/usr/bin/env python3` 表示在系统环境变量中查找`python3`解释器
# 作用：赋予脚本直接执行权限后（`chmod +x`），可通过`./script.py`直接运行
import rclpy
from rclpy.node import Node # 从`rclpy.node`模块导入`Node`基类，所有ROS2节点必须继承此类才能接入ROS网络

class NodePublisher02(Node): # 继承`Node`基类，使新类具备ROS节点能力
    def __init__(self,name): # 构造函数，​`self`​是指向实例自身的引用（类方法的第一个参数）
        super().__init__(name) # `super()`​用于获取父类（`Node`）的引用，调用父类构造函数，完成ROS节点注册
        self.get_logger().info("大家好，我是%s!" % name) # 获取节点内置日志记录器

def main(args=None):
    rclpy.init(args=args) # 初始化rclpy
    node = NodePublisher02("topic_publisher_02")  # 新建一个节点
    rclpy.spin(node) # 启动事件循环（Event Loop），使节点持续监听并处理传入事件（如订阅消息、服务请求、定时器回调等）
    rclpy.shutdown() # 安全关闭ROS2通信层，释放所有资源（如销毁节点、关闭网络连接、清理内存）

#—————————————————————————————————————————————————————————————————————————————————#
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

class NodeSubscribe02(Node):
    def __init__(self,name):
        super().__init__(name)
        self.get_logger().info("大家好，我是%s!" % name)

def main(args=None):
    rclpy.init(args=args) # 初始化rclpy
    node = NodeSubscribe02("topic_subscribe_02")  # 新建一个节点
    rclpy.spin(node) # 保持节点运行，检测是否收到退出指令（Ctrl+C）
    rclpy.shutdown() # 关闭rclpy
```
- 第二版：定义话题发布者与订阅者
```Python
#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from std_msgs.msg import String

class NodeSubscribe02(Node):

    def __init__(self, name):

        super().__init__(name)

        self.get_logger().info("Hello, I am %s!" % name)

        # create subscriber

        self.command_subscribe_ = self.create_subscription(String, "command", self.command_callback, 10)


    def command_callback(self, msg):

        speed = 0.0

        if msg.data == "backup":

            speed = -0.2

        self.get_logger().info(f'received [{msg.data}] command, publish speed {speed}')


def main(args=None):

    rclpy.init(args=args)

    node = NodeSubscribe02("topic_subscribe_02")

    rclpy.spin(node)

    rclpy.shutdown()

#—————————————————————————————————————————————————————————————————————————————————#
#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from std_msgs.msg import String


class NodePublisher02(Node):

    def __init__(self, name):

        super().__init__(name)

        self.get_logger().info("Hello, I am %s!" % name)


        # create publisher

        self.command_publisher_ = self.create_publisher(String, "command", 10)

        self.timer = self.create_timer(0.5, self.timer_callback)


    def timer_callback(self):

        msg = String()

        msg.data = 'backup'

        self.command_publisher_.publish(msg)

        self.get_logger().info(f'Have published command: {msg.data}')


def main(args=None):

    rclpy.init(args=args)

    node = NodePublisher02("topic_publisher_02")

    rclpy.spin(node)  # if received CTRL + C, break

    rclpy.shutdown()

```
### 4.2.4  ROS 2服务入门
- 服务通信介绍
	- C-S模式
		- 话题与服务的简易区别
			- 话题是没有返回的，适用于单向或大量的数据传递
			- 服务是双向的，客户端发送请求，服务端响应请求
	- 结构图
		- 图 1![[Pasted image 20250608102140.png]]
		- 图 2![[Pasted image 20250608102201.png]]
- 服务相关命令
	- 手动调用服务：
		- `ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts "{a: 5, b: 10}"`
		- call + 服务名 + 接口类型 + 发送的值
	- 查看服务接口类型
		- `ros2 service type /add_two_ints`
### 4.2.5  服务之RCLCPP实现
>使用ROS2的RCLCPP客户端库来实现服务
>创建对象：
>	控制节点（话题发布者）、被控节点（订阅者）
- 第一版：定义控制节点与被控节点
```C++
#include "rclcpp/rclcpp.hpp"

class ServiceServer01 : public rclcpp:Node {

private:

public:

	ServiceServer01(std::string name) : Node(name) {

		//RCLCPP_INFO() 类似于 printf 函数，用于在节点运行时向控制台输出格式化信息（如状态提示、变量值等）
		
		//this->get_logger() 获取当前节点的日志记录器对象，用于标识日志来源（例如节点名称）
		
		//可使用this->get_logger().info()，但优先推荐使用​RCLCPP_INFO​​,功能更全，适合需要条件控制的日志场景
		
		RCLCPP_INFO(this->get_logger(), "Node is launching: %s", name.c_str());
	
	}
}；

int main(int argc, char** argv) {

	rclcpp::init(argc, argv);
	
	auto node = std::make_shared<ServiceServer01>("service_server_01");
	
	rclcpp::spin(node);
	
	rclcpp::shutdown();
	
	return 0;

}
#—————————————————————————————————————————————————————————————————————————————————#
#include "rclcpp/rclcpp.hpp"

class ServiceClient01 : public rclcpp::Node {

private:

public:

	ServiceClient01(std::string name) : Node(name) {

		RCLCPP_INFO(this->get_logger(), "Node has launched: %s", name.c_str());
	
	}

};

  

int main(int argc, char** argv) {

	rclcpp::init(argc, argv);
	
	auto node = std::make_shared<ServiceClient01>("service_client_01");
	
	rclcpp::spin(node);
	
	rclcpp::shutdown();
	
	return 0;

}
```
- ROS 2底层工作流程
	- 当服务被调用时，ROS 2 自动完成以下操作：
		1. 接收客户端请求，构造 `Request` 对象
		2. 调用 `std::bind` 生成的闭包对象
		3. 将 `Request` 对象传入 `_1`，`Response` 对象传入 `_2`
		4. 执行 `handle_add_two_ints(request, response)`
		5. 将 `response` 发送回客户端
- 服务端实现
	- 导入接口
		- 三步走![[Pasted image 20250608222639.png]]
	- 编写代码
		- 典型代码分析
			- `rclcpp::Service<example_interfaces::srv::AddTwoInts>::SharedPtr add_ints_server_;`
				- `rclcpp::Service`：ROS 2的服务模板类，定义了服务端的行为框架
				- `example_interfaces::srv::AddTwoInts`：模板参数(服务接口类型)，指定了服务通信的数据结构(请求/响应格式)
				- `::SharedPtr`：类型别名(智能指针)，等价于`std::shared_ptr<rclcpp::Service<...>>`
				- `SharedPtr` 是 `Service` 类内部定义的​**​智能指针类型别名​**​，用于简化代码并统一内存管理规范![[Pasted image 20250608223422.png]]
			- 变量“add_ints_server_”初始化![[Pasted image 20250608223736.png]]
				- `std::bind` 的深层解析
					- 本质
						- `std::bind` 创建了一个​**​闭包对象​**​，将 `handle_add_two_ints` 与当前对象 (`this`) 绑定，并预留两个参数位供 ROS 2 填充请求和响应
					- 作用
						- 将成员函数与对象实例绑定，并预留参数位供 ROS 2 填充请求/响应
					- 参数构成![[Pasted image 20250609105426.png]]
					-  各参数说明![[Pasted image 20250609105621.png]]
					- 现代替代方案![[Pasted image 20250609111644.png]]
			- 回调函数![[Pasted image 20250609105928.png]]
```C++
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
```
- 客户端实现
	- API接口
		- 创建client：`create_client`
		- 创建发送请求API：`async_send_request`
			- 参数
				- request：请求的消息
				- CallBack：回调函数，用于异步接收服务器的返回
		- 等待服务上线：`wait_for_service`
			- 使用目的
				- 保证发送请求前服务端已启动，避免资源浪费
			- 不在Client中定义，而是在其父类中定义![[Pasted image 20250611082015.png]]
			- 参数
				- timeout：等待的时间
			- 返回值
				- true：服务上线
				- false：服务未上线
```C++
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
```
### 4.2.6  服务之RCLPY实现
- 客户端
```python
#1/usr/bin/env python3

import rclpy

from rclpy.node import Node

from example_interfaces.srv import AddTwoInts

  

class ServiceClient02(Node):

def __init__(self, name):

super().__init__(name)

self.get_logger().info("Node has launched: %s" % name)

self.add_ints_client_ = self.create_client(AddTwoInts, "add_two_ints_srv")

  

def result_callback_(self, result_future):

response = result_future.result()

self.get_logger().info(f"Received the result: {response.sum}")

  

def send_request(self, a, b):

while rclpy.ok() and self.add_ints_client_.wait_for_service(1) == False:

self.get_logger().info(f"Waiting for service start....")

  

request = AddTwoInts.Request()

request.a = a

request.b = b

# Python use add_done_callback() function to add callback function

self.add_ints_client_.call_async(request).add_done_callback(self.result_callback_)

  
  

def main(args = None):

rclpy.init(args = args)

  

node = ServiceClient02("service_client_02")

  

node.send_request(3, 4)

  

rclpy.spin(node)

rclpy.shutdown()
```
- 服务端
```python
#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from example_interfaces.srv import AddTwoInts

  

class ServiceServer02(Node):

def __init__(self, name):

super().__init__(name)

self.get_logger().info("Node has launched: %s" % name)

self.add_ints_server_ = self.create_service(AddTwoInts, "add_two_ints_srv", self.handle_add_two_ints)

  

def handle_add_two_ints(self, request, response):

self.get_logger().info(f"Received the request, caculate {request.a} + {request.b}")

response.sum = request.a + request.b

return response

  
  

def main(args = None):

rclpy.init(args = args)

  

node = ServiceServer02("service_server_02")

  

rclpy.spin(node)

rclpy.shutdown()
```
### 4.2.6  ROS 2接口介绍
- ROS 2接口介绍
	- 实质
		- 接口是一种规范
	- 使用缘由
		- 统一标准，便于生态建设
- 接口文件内容
	- 可以定义的接口的三种类型
		- 话题、服务、动作(Action)均支持自定义接口，除了参数Parameters
	- 接口形式
		- 话题接口格式：xxx.msg
		- 服务接口格式：xxx.srv
		- 动作接口格式：xxx.action
	- 接口数据类型
		- 根据引用方式不同可以分为**基础类型**和**包装类型**两类
	- 接口如何生成代码
		- 文件转换过程![[Pasted image 20250611110947.png]]
- 自定义接口实践
	- 场景定义
		- 控制机器人移动指定距离
	- 节点定义
		- 机器人节点：对外提供“移动指定距离”服务，移动完成后返回当前位置，同时对外发布机器人的位置和状态（是否在移动）
		- 机器人控制节点，通过服务控制机器人“移动指定距离”，并实时获取机器人的当前位置和状态
	- 条件假设
		- 假设机器人在坐标轴上，只能前后移动
	- 定义接口
		- 服务接口![[Pasted image 20250612132416.png]]
		- 话题接口，基础类型![[Pasted image 20250612132428.png]]
		- 话题接口，混合包装类型![[Pasted image 20250612132535.png]]
	- 创建接口功能包编写接口
		- `ros2 pkg create example_ros2_interfaces --build-type ament_cmake --dependencies rosidl_default_generators geometry_msgs`
		- 注意功能包类型必须为：ament_cmake
- ROS 2接口常用CLI命令
	- 查看接口列表：`ros2 interface list`
### 4.2.7  自定义接口RCLCPP实战
- 创建功能包和节点
	- 节点
		- 机器人节点：提供控制机器人移动服务，发布机器人状态话题
		- 控制节点：发送控制机器人移动请求，订阅机器人状态话题
### 4.2.8  自定义接口RCLPY实战

## 4.3  进阶篇