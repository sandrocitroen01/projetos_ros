#!/usr/bin/env python3
import math
import rospy
from sensor_msgs.msg import JointState

rospy.init_node("acenar")
pub = rospy.Publisher("/joint_states", JointState, queue_size=10)

msg = JointState()
msg.name = ["junta_base", "junta_ombro", "junta_cotovelo", "junta_punho"]

inicio = rospy.Time.now()
taxa = rospy.Rate(30)
while not rospy.is_shutdown():
    t = (rospy.Time.now() - inicio).to_sec()

    base = 0.3 * math.sin(0.5 * t)
    ombro = 0.4
    cotovelo = -0.7
    punho = 0.9 * math.sin(2.0 * t)

    msg.header.stamp = rospy.Time.now()
    msg.position = [base, ombro, cotovelo, punho]
    pub.publish(msg)
    taxa.sleep()