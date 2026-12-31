#!/usr/bin/env python3
import math
import rospy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose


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
    rospy.wait_for_message("/turtle1/pose", Pose)
    rospy.sleep(0.1)

rospy.init_node("poligono")

lados = rospy.get_param("~lados", 4)
tamanho = rospy.get_param("~tamanho", 2.0)

pub = rospy.Publisher("/turtle1/cmd_vel", Twist, queue_size=10)
rospy.sleep(1.0)

angulo = 2 * math.pi / lados

for lado in range(lados):
    rospy.loginfo("Lado %d de %d", lado + 1, lados)
    mover(1.0, 0.0, tamanho)
    mover(0.0, 1.0, angulo)

rospy.loginfo("Desenho pronto!")