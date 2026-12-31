#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist


rospy.init_node("circulo")
pub = rospy.Publisher("/turtle1/cmd_vel", Twist, queue_size=10)

msg = Twist()
msg.linear.x = 2.0
msg.angular.z = 1.0


taxa = rospy.Rate(10)
while not rospy.is_shutdown():
    pub.publish(msg)
    taxa.sleep()