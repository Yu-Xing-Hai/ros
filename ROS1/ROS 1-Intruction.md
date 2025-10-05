# ROS 1项目架构介绍
- 层级关系图![[Pasted image 20250606222901.png]]
## 工作空间
- **​定义​**​：工作空间是ROS项目的根目录，用于组织代码、依赖和编译输出
- ​**​目录结构​**​：
    - `src/`：存放所有功能包源码（​**​核心位置​**​）
	    - 见功能包小节
    - `build/`：编译生成的中间文件（如CMake缓存）
    - `devel/`：编译后的可执行文件、环境变量脚本（如 `setup.bash`）
    - `install/`（可选）：安装目标文件的位置
- ​**​作用​**​：提供统一环境管理多个功能包，支持编译、调试和运行
## 功能包
- **定义​**​：ROS的最小功能单元，包含实现特定任务的代码、配置和资源
- ​**​关键文件​**​：
    - `CMakeLists.txt`：配置编译规则（如依赖项、可执行文件）
    - `package.xml`：声明包名、版本、依赖（如 `roscpp`、`std_msgs`）
- ​**​典型目录​**​：
    - `src/`：C++节点源码
	    - 见节点小节
    - `scripts/`：Python节点脚本
    - `launch/`：启动多个节点的配置文件
- ​**​与工作空间关系​**​：功能包必须位于工作空间的 `src/` 目录下
## 节点
- **定义​**​：**独立的可执行进程**，实现单一功能（如传感器读取、运动控制）
- ​**​特性​**​：
    - 每个节点对应功能包中的一个可执行文件（C++）或脚本（Python）
    - 通过话题（Topic）、服务（Service）与其他节点通信
- ​**​与功能包关系​**​：节点代码存储在功能包的 `src/` 或 `scripts/` 目录中
# 项目构建
## 添加自定义节点
### Python节点
- 添加节点文件到功能包​
	- **存放位置​**​：将新写的 Python 节点文件（如 `new_node.py`）放入功能包的 `scripts/` 目录下
	- 赋予该节点文件可执行权限：`chmod +x scripts/new_node.py` 
- 修改编译配置文件（CMakeLists.txt）​
	- 在功能包的 `CMakeLists.txt` 中添加新节点的安装指令![[Pasted image 20250606223921.png]]
		- **关键点：**
			- 在 `catkin_install_python` 的 `PROGRAMS` 列表中添加新文件名
			- 确保路径正确（如 `scripts/new_node.py`）
- 检查依赖声明（package.xml）
	- 如果新节点引用了**新的 ROS 依赖**（如新增消息类型或服务），需在 `package.xml` 中添加对应依赖项
	- `<depend>new_dependency</depend> <!-- 例如 sensor_msgs、tf 等 -->`
- 编译
	- 选项一：重新编译工作空间
		- 使用命令集如下
			- 进入工作空间
			- `catkin clean`
			- `catkin build`
	- 选项二：​**​仅编译特定功能包**
		- 进入工作空间：`cd ~/catkin_ws`
		- 编译特定功能包：`catkin build package_name`
- 运行新节点​
	- 直接运行新节点：`rosrun your_package new_node.py`
- **修改节点后的操作**
	- 若没有变更依赖关系，也没有新增任何依赖
		- 直接重新运行节点
			- Python 是解释型语言，修改后无需编译即可生效
	- 其他情况![[Pasted image 20250607105146.png]]
### C++节点