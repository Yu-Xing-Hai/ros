#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import math
import rospy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Pose2D, Pose, Twist, PoseWithCovarianceStamped, TransformStamped
from serial_trans_recv import Board
from mecanum import MecanumChassis
from sensor_msgs.msg import Imu  # IMU消息格式


# 定义里程计位姿和速度的协方差，分别对应运动和停止状态
ODOM_POSE_COVARIANCE = [1e-3, 0, 0, 0, 0, 0, 
                        0, 1e-3, 0, 0, 0, 0,
                        0, 0, 1e6, 0, 0, 0,
                        0, 0, 0, 1e6, 0, 0,
                        0, 0, 0, 0, 1e6, 0,
                        0, 0, 0, 0, 0, 1e3]

ODOM_POSE_COVARIANCE_STOP = [1e-9, 0, 0, 0, 0, 0, 
                             0, 1e-3, 1e-9, 0, 0, 0,
                             0, 0, 1e6, 0, 0, 0,
                             0, 0, 0, 1e6, 0, 0,
                             0, 0, 0, 0, 1e6, 0,
                             0, 0, 0, 0, 0, 1e-9]


ODOM_TWIST_COVARIANCE = [1e-3, 0, 0, 0, 0, 0, 
                         0, 1e-3, 0, 0, 0, 0,
                         0, 0, 1e6, 0, 0, 0,
                         0, 0, 0, 1e6, 0, 0,
                         0, 0, 0, 0, 1e6, 0,
                         0, 0, 0, 0, 0, 1e3]

ODOM_TWIST_COVARIANCE_STOP = [1e-9, 0, 0, 0, 0, 0, 
                              0, 1e-3, 1e-9, 0, 0, 0,
                              0, 0, 1e6, 0, 0, 0,
                              0, 0, 0, 1e6, 0, 0,
                              0, 0, 0, 0, 1e6, 0,
                              0, 0, 0, 0, 0, 1e-9]


# 角度转四元数
def rpy2qua(roll, pitch, yaw):
    cy = math.cos(yaw*0.5)
    sy = math.sin(yaw*0.5)
    cp = math.cos(pitch*0.5)
    sp = math.sin(pitch*0.5)
    cr = math.cos(roll * 0.5)
    sr = math.sin(roll * 0.5)
    
    q = Pose()
    q.orientation.w = cy * cp * cr + sy * sp * sr
    q.orientation.x = cy * cp * sr - sy * sp * cr
    q.orientation.y = sy * cp * sr + cy * sp * cr
    q.orientation.z = sy * cp * cr - cy * sp * sr
    return q.orientation

# 四元数转角度
def qua2rpy(x, y, z, w):
    roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = math.asin(2 * (w * y - x * z))
    yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (z * z + y * y))
  
    return roll, pitch, yaw

class Controller:
    def __init__(self):
        rospy.init_node('odom_publisher', anonymous=False)
        self.gravity = 9.80665
        # 系统频率
        self.freq = rospy.get_param('~freq', 100)
        # 里程记的相关话题信息
        self.pub_odom_topic = rospy.get_param('~pub_odom_topic','true')
        self.odom_topic = rospy.get_param('~odom_topic','odom_raw')
        self.base_frame_id = rospy.get_param('~base_frame_id', 'base_footprint')
        self.odom_frame_id = rospy.get_param('~odom_frame_id', 'odom')
        self.pub_odom_transform = rospy.get_param('~pub_odom_transform','true')

        # 接收机器人的速度信息
        self.cmd_vel = rospy.get_param('~cmd_vel', '/controller/cmd_vel')
        rospy.Subscriber(self.cmd_vel, Twist, self.cmd_vel_callback)     
        
        self.x = 0
        self.y = 0
        self.linear_x = 0
        self.linear_y = 0
        self.angular_z = 0
        self.pose_yaw = 0
        self.last_time = None
        self.current_time = None

        self.board = Board()  # 初始化串口通信板
        self.board.enable_reception()    # 启动接收数据
        self.mecanum = MecanumChassis()  

        # imu话题发布目标
        self.IMU_FRAME = rospy.get_param('~imu_frame', 'imu_frame')
        # imu 话题信息
        publish_topic = rospy.get_param("imu_topic",'/ros_robot_controller/imu_raw')
        self.imu_pub = rospy.Publisher(publish_topic, Imu, queue_size=1)


        if self.pub_odom_topic:
            # self.odom_broadcaster = tf2_ros.TransformBroadcaster()  # 定义TF变换广播者
            self.odom_trans = TransformStamped()
            self.odom_trans.header.frame_id = self.odom_frame_id
            self.odom_trans.child_frame_id = self.base_frame_id
            
            self.odom = Odometry()
            #print(self.odom)  

            self.odom.header.frame_id = self.odom_frame_id
            self.odom.child_frame_id = self.base_frame_id
            
            self.odom.pose.covariance = ODOM_POSE_COVARIANCE
            self.odom.twist.covariance = ODOM_TWIST_COVARIANCE
            
            self.odom_pub = rospy.Publisher(self.odom_topic, Odometry, queue_size=10)
            self.dt = 1.0/self.freq
            
            rospy.Timer(rospy.Duration(self.dt), self.cal_odom_fun)
        
        # self.pose_pub = rospy.Publisher('set_pose', PoseWithCovarianceStamped, queue_size=1)
        # rospy.Subscriber('set_odom', Pose2D, self.set_odom)
        
        rate = rospy.Rate(self.freq)
        running = True  
        try:  
            while running:  
                data = self.board.get_imu()
                # print('data',data)
                if data is not None:
                    # 将获取到的数据进行临时存放
                    ax, ay, az, gx, gy, gz = data
                    msg = Imu()
                    # imu数据坐标的id
                    msg.header.frame_id = self.IMU_FRAME

                    msg.header.stamp = rospy.Time.now()
                    
                    # imu数据的四元素
                    msg.orientation.w = 0
                    msg.orientation.x = 0
                    msg.orientation.y = 0
                    msg.orientation.z = 0

                    # imu数据当中的线减速度转化
                    msg.linear_acceleration.x = ax * self.gravity 
                    msg.linear_acceleration.y = ay * self.gravity
                    msg.linear_acceleration.z = az * self.gravity

                    # imu中角速度转化（将角度从度数转换为弧度)
                    msg.angular_velocity.x = math.radians(gx)
                    msg.angular_velocity.y = math.radians(gy)
                    msg.angular_velocity.z = math.radians(gz)

                    # imu消息当中三种数据的协方差矩阵
                    msg.orientation_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]
                    msg.angular_velocity_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]
                    msg.linear_acceleration_covariance = [0.0004, 0, 0, 0, 0.0004, 0, 0, 0, 0.004]
                    self.imu_pub.publish(msg)
                if rospy.is_shutdown():
                    # 如果收到关闭请求，则退出循环  
                    running = False
                    
                    print("ROS shutdown request received. Exiting loop.")
                # 你可以在这里添加延时，避免忙等待  
                rate.sleep()  
    
        except rospy.ROSInterruptException:  
            # 这个异常通常由Ctrl+C触发，或者ROS master关闭时触发  
            print("ROS node interrupted, exiting.")  
        except Exception as e:  
            # 捕获其他异常  
            print(f"An exception occurred: {e}")  
            # 在这里你可以选择记录异常信息、尝试恢复或者安全地退出  


    def cmd_vel_callback(self, msg):
        self.linear_x = msg.linear.x
        self.linear_y = msg.linear.y
        self.angular_z = msg.angular.z
        speed = math.sqrt(self.linear_x ** 2 + self.linear_y ** 2)
        direction = math.atan2(self.linear_x, self.linear_y)
        direction = math.pi * 2 + direction if direction < 0 else direction
        speeds = self.mecanum.set_velocity(speed, direction, self.angular_z)
        self.set_motor_state(speeds)
    
    # 设置电机速度
    def set_motor_state(self, motor_speeds):
        motor_speed_data = [[motor_speed['id'], motor_speed['rps']] for motor_speed in motor_speeds]
        self.board.set_motor_speed(motor_speed_data)  # 通过串口发送速度命令到电机驱动板


    def cal_odom_fun(self, event):
        self.current_time = rospy.Time.now()
       
        if self.last_time is None:
            self.dt = 0
        else:
            # 计算时间间隔
            self.dt = (self.current_time - self.last_time).to_sec()
        
        self.odom.header.stamp = self.current_time
        
        self.x += math.cos(self.pose_yaw)*self.linear_x*self.dt - math.sin(self.pose_yaw)*self.linear_y*self.dt
        self.y += math.sin(self.pose_yaw)*self.linear_x*self.dt + math.cos(self.pose_yaw)*self.linear_y*self.dt 
        self.odom.pose.pose.position.x = self.x 

        self.odom.pose.pose.position.y = self.y
        self.odom.pose.pose.position.z = 0
       
        self.pose_yaw += self.angular_z*self.dt
        
        self.odom.pose.pose.orientation = rpy2qua(0, 0, self.pose_yaw)
        self.odom.twist.twist.linear.x = self.linear_x
        self.odom.twist.twist.linear.y = self.linear_y
        self.odom.twist.twist.angular.z = self.angular_z

        self.odom.pose.covariance = ODOM_POSE_COVARIANCE_STOP
        self.odom.twist.covariance = ODOM_TWIST_COVARIANCE_STOP


        # self.odom_broadcaster.sendTransform(self.odom_trans)
        self.odom_pub.publish(self.odom)
        # self.pub_imu_data(self.imu_pub)
        self.last_time = self.current_time


    def pub_imu_data(self, pub):
        # 获取imu数据
        data = self.board.get_imu()
        print('data',data)
        if data is not None:
            # 将获取到的数据进行临时存放
            ax, ay, az, gx, gy, gz = data
            msg = Imu()
            # imu数据坐标的id
            msg.header.frame_id = self.IMU_FRAME

            msg.header.stamp = rospy.Time.now()
            
            # imu数据的四元素
            msg.orientation.w = 0
            msg.orientation.x = 0
            msg.orientation.y = 0
            msg.orientation.z = 0

            # imu数据当中的线减速度转化
            msg.linear_acceleration.x = ax * self.gravity 
            msg.linear_acceleration.y = ay * self.gravity
            msg.linear_acceleration.z = az * self.gravity

            # imu中角速度转化（将角度从度数转换为弧度)
            msg.angular_velocity.x = math.radians(gx)
            msg.angular_velocity.y = math.radians(gy)
            msg.angular_velocity.z = math.radians(gz)

            # imu消息当中三种数据的协方差矩阵
            msg.orientation_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]
            msg.angular_velocity_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]
            msg.linear_acceleration_covariance = [0.0004, 0, 0, 0, 0.0004, 0, 0, 0, 0.004]
            pub.publish(msg)


if __name__ == "__main__":
    node = Controller()