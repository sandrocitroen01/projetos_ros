#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Point, Twist

objeto = Point()
ultima_vez = rospy.Time(0)


def recebe_objeto(msg):
    global objeto, ultima_vez
    objeto = msg
    ultima_vez = rospy.Time.now()


def filtra(valor):
    if abs(valor) < 0.2:
        return 0.0
    return valor


rospy.init_node("controle")
pub = rospy.Publisher("/turtle1/cmd_vel", Twist, queue_size=1)
rospy.Subscriber("/objeto", Point, recebe_objeto)

taxa = rospy.Rate(20)
while not rospy.is_shutdown():
    msg = Twist()
    if (rospy.Time.now() - ultima_vez).to_sec() < 0.5:
        msg.linear.x = 2.0 * filtra(objeto.y)
        msg.angular.z = -2.0 * filtra(objeto.x)
    pub.publish(msg)
    taxa.sleep()