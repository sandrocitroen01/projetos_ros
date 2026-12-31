#!/usr/bin/env python3
import rospy
from turtlesim.msg import Pose


def recebe_pose(msg):
    rospy.loginfo_throttle(1, "x = %.1f   y = %.1f" % (msg.x, msg.y))


rospy.init_node("ouvinte")
rospy.Subscriber("/turtle1/pose", Pose, recebe_pose)
rospy.spin()