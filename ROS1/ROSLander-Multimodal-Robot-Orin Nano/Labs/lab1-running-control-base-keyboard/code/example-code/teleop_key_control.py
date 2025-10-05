#!/usr/bin/env python3
# encoding: utf-8
import rospy
import sys
import select
import tty
import termios
from geometry_msgs.msg import Twist

LIN_VEL = 0.2
ANG_VEL = 0.5
msg = """
Control Your Robot!
---------------------------
Moving around:
   q    w    e
   a    s    d
"""

e = """
Communications Failed
"""

def getKey():
    key = ''
    old_term = termios.tcgetattr(sys.stdin)
    new_attr = termios.tcgetattr(sys.stdin)
    new_attr[3] = new_attr[3] & ~termios.ICANON & ~termios.ECHO
    try:
        tty.setcbreak(sys.stdin.fileno())
        timeout = 0.1
        rlist, _, _ = select.select([sys.stdin], [], [], timeout)
        if rlist:
            key = sys.stdin.read(1)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_term)
    return key


if __name__ == "__main__":


    rospy.init_node('teleop')
    mecanum_pub = rospy.Publisher('controller/cmd_vel', Twist, queue_size=10)

    status = 0
    target_linear_vel = 0.0
    target_angular_vel = 0.0
    control_linear_vel = 0.0
    control_lineary_vel = 0.0
    control_angular_vel = 0.0
    last_x = 0
    last_y = 0
    last_z = 0
    count = 0

    try:
        print(msg)
        while not rospy.is_shutdown():
            key = getKey()

            if key == 'w':
                control_linear_vel = LIN_VEL
                control_lineary_vel = 0
            elif key == 'a':
                control_angular_vel = ANG_VEL
                control_linear_vel = 0
                control_lineary_vel = 0
            elif key == 'd':
                control_angular_vel = -ANG_VEL
                control_linear_vel = 0
                control_lineary_vel = 0
            elif key == 's':
                control_linear_vel = -LIN_VEL
                control_lineary_vel = 0
            elif key == 'q':
                control_lineary_vel = LIN_VEL
                control_linear_vel = 0
            elif key == 'e':
                control_lineary_vel = -LIN_VEL
                control_linear_vel = 0
            elif key == '':
                control_angular_vel = 0
            else:
                if (key == '\x03'):
                    break

            twist = Twist()

            twist.linear.x = control_linear_vel
            twist.linear.y = control_lineary_vel
            twist.linear.z = 0.0

            twist.angular.x = 0.0
            twist.angular.y = 0.0
            twist.angular.z = control_angular_vel

            if last_x != control_linear_vel or last_y != control_lineary_vel or last_z != control_angular_vel:
                mecanum_pub.publish(twist)
            
                last_x = control_linear_vel
                last_y = control_lineary_vel
                last_z = control_angular_vel
    except:
        print(e)
        print(str(ex))

    finally:
        twist = Twist()
        twist.linear.x = 0.0
        twist.linear.y = 0.0
        twist.linear.z = 0.0
        twist.angular.x = 0.0
        twist.angular.y = 0.0
        twist.angular.z = 0.0
        mecanum_pub.publish(twist)