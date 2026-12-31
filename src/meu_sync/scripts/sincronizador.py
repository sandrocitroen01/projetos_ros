#!/usr/bin/env python3
import message_filters
import rospy
from sensor_msgs.msg import Image, LaserScan

diferencas = []
lasers = 0


def conta_laser(msg):
    global lasers
    lasers += 1


def recebe_par(imagem, scan):
    dif = (scan.header.stamp - imagem.header.stamp).to_sec() * 1000
    diferencas.append(dif)


def resumo(evento):
    global lasers
    if diferencas and lasers:
        media = sum(diferencas) / len(diferencas)
        rospy.loginfo("media %.1f ms   menor %.1f   maior %.1f   pares %d de %d",
                      media, min(diferencas), max(diferencas),
                      len(diferencas), lasers)
    else:
        rospy.logwarn("Nenhum par encontrado")
    diferencas.clear()
    lasers = 0


rospy.init_node("sincronizador")
tolerancia = rospy.get_param("~tolerancia", 0.05)

sub_imagem = message_filters.Subscriber("/camera/imagem", Image,
                                        queue_size=1, buff_size=2**24)
sub_scan = message_filters.Subscriber("/scan", LaserScan, queue_size=1)
sub_scan.registerCallback(conta_laser)

sync = message_filters.ApproximateTimeSynchronizer(
    [sub_imagem, sub_scan], queue_size=10, slop=tolerancia)
sync.registerCallback(recebe_par)

rospy.Timer(rospy.Duration(5), resumo)
rospy.spin()