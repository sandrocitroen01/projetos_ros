#!/usr/bin/env python3
import math
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped, Twist
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker, MarkerArray

PAREDE = 4.0      # a sala vai de -4 a 4 metros
ALCANCE = 5.0     # ate onde o laser enxerga
RAIO_ROBO = 0.2

# Obstaculos redondos: (x, y, raio)
OBSTACULOS = [(2.0, 0.3, 0.4), (-2.0, 1.5, 0.5), (0.5, -2.2, 0.4),
              (-1.8, -1.8, 0.3), (1.2, 2.5, 0.35)]

x, y, theta = 0.0, 0.0, 0.0
cmd = Twist()
ultima_vez = rospy.Time(0)


def recebe_cmd(msg):
    global cmd, ultima_vez
    cmd = msg
    ultima_vez = rospy.Time.now()


def bateu(px, py):
    if abs(px) > PAREDE - RAIO_ROBO or abs(py) > PAREDE - RAIO_ROBO:
        return True
    for ox, oy, raio in OBSTACULOS:
        if math.hypot(px - ox, py - oy) < raio + RAIO_ROBO:
            return True
    return False


def mede(px, py, angulo):
    """Anda pelo raio, de 2 em 2 cm, ate encostar em alguma coisa."""
    dist = 0.0
    while dist < ALCANCE:
        rx = px + dist * math.cos(angulo)
        ry = py + dist * math.sin(angulo)
        if abs(rx) > PAREDE or abs(ry) > PAREDE:
            return dist
        for ox, oy, raio in OBSTACULOS:
            if (rx - ox) ** 2 + (ry - oy) ** 2 < raio ** 2:
                return dist
        dist += 0.02
    return float("inf")


def publica_posicao():
    t = TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = "mapa"
    t.child_frame_id = "base_link"
    t.transform.translation.x = x
    t.transform.translation.y = y
    t.transform.rotation.z = math.sin(theta / 2)
    t.transform.rotation.w = math.cos(theta / 2)
    tf.sendTransform(t)


def publica_laser():
    scan = LaserScan()
    scan.header.stamp = rospy.Time.now()
    scan.header.frame_id = "laser"
    scan.angle_min = -math.pi / 2
    scan.angle_max = math.pi / 2
    scan.angle_increment = math.radians(3)
    scan.range_min = 0.0
    scan.range_max = ALCANCE

    # O laser fica no nariz, 12 cm a frente do centro
    lx = x + 0.12 * math.cos(theta)
    ly = y + 0.12 * math.sin(theta)
    for i in range(61):
        angulo = theta + scan.angle_min + i * scan.angle_increment
        scan.ranges.append(mede(lx, ly, angulo))
    pub_scan.publish(scan)


def desenha(lista, tipo, px, py, largura, fundura, cor):
    m = Marker()
    m.header.frame_id = "mapa"
    m.id = len(lista.markers)
    m.type = tipo
    m.pose.position.x = px
    m.pose.position.y = py
    m.pose.position.z = 0.25
    m.pose.orientation.w = 1.0
    m.scale.x, m.scale.y, m.scale.z = largura, fundura, 0.5
    m.color.r, m.color.g, m.color.b = cor
    m.color.a = 1.0
    lista.markers.append(m)


def publica_mundo():
    lista = MarkerArray()
    for lado in (-1, 1):
        desenha(lista, Marker.CUBE, lado * 4.05, 0, 0.1, 8.2, (0.6, 0.6, 0.6))
        desenha(lista, Marker.CUBE, 0, lado * 4.05, 8.2, 0.1, (0.6, 0.6, 0.6))
    for ox, oy, raio in OBSTACULOS:
        desenha(lista, Marker.CYLINDER, ox, oy, 2 * raio, 2 * raio, (1.0, 0.5, 0.0))
    pub_mundo.publish(lista)


rospy.init_node("simulador")
tf = tf2_ros.TransformBroadcaster()
pub_scan = rospy.Publisher("/scan", LaserScan, queue_size=1)
pub_mundo = rospy.Publisher("/mundo", MarkerArray, queue_size=1, latch=True)
rospy.Subscriber("/cmd_vel", Twist, recebe_cmd)
publica_mundo()

dt = 1.0 / 10
taxa = rospy.Rate(10)
while not rospy.is_shutdown():
    if (rospy.Time.now() - ultima_vez).to_sec() < 0.5:
        theta += cmd.angular.z * dt
        novo_x = x + cmd.linear.x * math.cos(theta) * dt
        novo_y = y + cmd.linear.x * math.sin(theta) * dt
        if bateu(novo_x, novo_y):
            rospy.logwarn_throttle(1, "Bateu!")
        else:
            x, y = novo_x, novo_y

    publica_posicao()
    publica_laser()
    taxa.sleep()