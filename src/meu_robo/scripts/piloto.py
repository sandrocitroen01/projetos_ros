#!/usr/bin/env python3
import math
import rospy
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

DISTANCIA_SEGURA = 0.7
girando = 0      # 0 = andando, 1 = esquerda, -1 = direita


def menor_distancia(scan, inicio, fim):
    menor = scan.range_max
    for i, dist in enumerate(scan.ranges):
        graus = math.degrees(scan.angle_min + i * scan.angle_increment)
        if inicio <= graus <= fim and dist < menor:
            menor = dist
    return menor


def recebe_scan(scan):
    global girando

    # 1. Perceber
    direita = menor_distancia(scan, -90, -30)
    frente = menor_distancia(scan, -30, 30)
    esquerda = menor_distancia(scan, 30, 90)

    # 2. Decidir
    if girando == 0 and frente < DISTANCIA_SEGURA:
        girando = 1 if esquerda > direita else -1
        lado = "esquerda" if girando == 1 else "direita"
        rospy.loginfo("Obstaculo a %.1f m, girando para a %s", frente, lado)
    elif girando != 0 and frente > DISTANCIA_SEGURA + 0.3:
        girando = 0
        rospy.loginfo("Caminho livre")

    # 3. Agir
    msg = Twist()
    if girando == 0:
        msg.linear.x = 0.5
        if min(esquerda, direita) < 0.4:
            msg.angular.z = 0.6 if esquerda > direita else -0.6
    else:
        msg.angular.z = 1.0 * girando
    pub.publish(msg)


rospy.init_node("piloto")
pub = rospy.Publisher("/cmd_vel", Twist, queue_size=1)
rospy.Subscriber("/scan", LaserScan, recebe_scan, queue_size=1)
rospy.spin()