#!/usr/bin/env python3
import math
import rospy
from geometry_msgs.msg import Twist


def mover(linear, angular, duracao):
    msg = Twist()
    msg.linear.x = linear
    msg.angular.z = angular

    taxa = rospy.Rate(50)
    fim = rospy.Time.now() + rospy.Duration(duracao)
    while rospy.Time.now() < fim and not rospy.is_shutdown():
        pub.publish(msg)
        taxa.sleep()

    pub.publish(Twist())
    rospy.sleep(0.2)


rospy.init_node("quadrado")
pub = rospy.Publisher("/turtle1/cmd_vel", Twist, queue_size=10)
rospy.sleep(1.0)

for lado in range(4):
    rospy.loginfo("Lado %d", lado + 1)
    mover(1.0, 0.0, 2.0)
    mover(0.0, 1.0, math.pi / 2)

rospy.loginfo("Quadrado pronto!")