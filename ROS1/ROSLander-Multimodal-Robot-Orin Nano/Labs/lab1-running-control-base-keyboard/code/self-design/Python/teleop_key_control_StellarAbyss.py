'''
本代码功能解释如下：
1. 初始化一个名为 "teleop" 的 ROS 节点​​
2. 创建向controller/cmd_vel话题发布信息的发布者【√】
3. 使用相关函数捕获键盘输入并将其映射为对应message
    2.1 捕获键盘输入【√】
    2.2 获取消息格式【√】
    2.3 映射键盘输入【√】
    2.4 构造message【√】
4. 将构造好的message利用发布器发送到控制话题中，完成运动指令发布【√】
'''
import rospy
import termios
import tty
import sys
import select
from geometry_msgs.msg import Twist  # 引入控制小车移动的命令格式

LIN_VEL = 0.2  # 恒定线速度
ANG_VEL = 0.5  # 恒定角速度

msg = """
StellarAbyss's remote controller
---------------------------------
Moving around:
   q    w    e
   a    s    d
"""

exception = """
Communications Failed
"""

def getKey():  # 用于捕获键盘输入
    key = ''

    # 保存当前终端配置，便于Roll-back
    # sys.stdin：底层输入控制，input()是对其的封装
    old_term = termios.tcgetattr(sys.stdin)

    # 创建新终端配置，同时禁用终端回显和行缓冲
    # ICANON：禁用后，无需按回车即可读取输入，实现实时按键响应
    # ECHO：禁用后，无按键回显，隐藏用户输入
    new_term = termios.tcgetattr(sys.stdin)
    new_term[3] = new_term[3] & ~termios.ICANON & ~termios.ECHO

    try:  # 异常安全
        # 设置终端为原始模式，即立即响应按键
        tty.setcbreak(sys.stdin.fileno())

        # 设置超时监听
        timeout = 0.1

        # 监听标准输入，超时则返回空列表
        # select.select()：非阻塞监听输入
        # 返回三元组 (rlist可读列表, wlist是否可写入数据, xlist是否发生错误)，仅用 rlist 判断输入
        rlist, _, _ = select.select([sys.stdin], [], [], timeout)

        if rlist:  # 如果检测到按键，则读取单个字符
            key = sys.stdin.read(1)
    finally:
        # 强制恢复原始终端配置，避免终端行为异常
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_term)

    return key  # 无按键时，返回空字符串




# step one
if __name__ == "__main__":  # 直接运行该文件时测试下面代码，被其他包import导入时，不触发下面的测试代码
    rospy.init_node("teleop")  # 初始化teleop节点，将其挂载到ROS master节点下

    # teleop节点创建发布者，用于节点向话题发布message，即messagePublisher是teleop节点​​内部的通信组件，用于将生成的Twist消息发布到指定话题
    # cmd_vel：​​标准的速度控制话题，Twist：消息类型，queue_size = 10：消息队列容量
    messagePublisher = rospy.Publisher('controller/cmd_vel', Twist, queue_size = 10)

    # Twist消息格式参数初始化
    status = 0
    target_linear_vel = 0.0
    target_angular_vel = 0.0
    control_linearx_vel = 0.0
    control_lineary_vel = 0.0
    control_angular_vel = 0.0
    last_linearx_vel = 0
    last_lineary_vel = 0
    last_angular_vel = 0
    count = 0

    try: # 完成按键映射及message构造
        print(msg)
        
        while not rospy.is_shutdown():
            key = getKey()

            if key == 'w':
                control_linearx_vel = LIN_VEL
                control_lineary_vel = 0
            elif key == 's':
                control_linearx_vel = -LIN_VEL
                control_lineary_vel = 0
            elif key == 'a':
                control_linearx_vel = 0
                control_lineary_vel = 0
                control_angular_vel = ANG_VEL
            elif key == 'd':
                control_linearx_vel = 0
                control_lineary_vel = 0
                control_angular_vel = -ANG_VEL
            elif key == 'q':
                control_linearx_vel = 0
                control_lineary_vel = LIN_VEL
            elif key == 'e':
                control_linearx_vel = 0
                control_lineary_vel = -LIN_VEL
            elif key == '':
                control_linearx_vel = 0
                control_lineary_vel = 0
                control_angular_vel = 0
            else:
                if(key == '\x03'):  # \x03 是 ASCII 码的 ​​ETX (End of Text)​​ 字符，对应键盘的 ​​Ctrl+C​​
                    break
            
            twist = Twist()  # 创建message实例

            # 初始化将要发送的message消息
            twist.linear.x = control_linearx_vel
            twist.linear.y = control_lineary_vel
            twist.linear.z = 0.0

            twist.angular.x = 0.0
            twist.angular.y = 0.0
            twist.angular.z = control_angular_vel

            if last_linearx_vel != control_linearx_vel or last_lineary_vel != control_lineary_vel or last_angular_vel != control_angular_vel:
                messagePublisher.publish(twist)

                last_linearx_vel = control_linearx_vel
                last_lineary_vel = control_lineary_vel
                last_angular_vel = control_angular_vel
    except:  # 异常处理
        print(exception)

    finally:  # 无论try内是否发生错误，都会执行finally中代码
        twist = Twist()
        twist.linear.x = 0.0
        twist.linear.y = 0.0
        twist.linear.z = 0.0
        twist.angular.x = 0.0
        twist.angular.y = 0.0
        twist.angular.z = 0.0
        messagePublisher.publish(twist) # 发送空指令