#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import Image, LaserScan

ultima_imagem = None
diferencas = []


def recebe_imagem(msg):
    global ultima_imagem
    ultima_imagem = msg


def recebe_scan(msg):
    if ultima_imagem is None:
        return

    dif = (msg.header.stamp - ultima_imagem.header.stamp).to_sec() * 1000
    diferencas.append(dif)

    if len(diferencas) == 50:
        media = sum(diferencas) / 50
        rospy.loginfo("media %.1f ms   menor %.1f   maior %.1f",
                      media, min(diferencas), max(diferencas))
        diferencas.clear()


rospy.init_node("medidor")
rospy.Subscriber("/camera/imagem", Image, recebe_imagem,
                 queue_size=1, buff_size=2**24)
rospy.Subscriber("/scan", LaserScan, recebe_scan, queue_size=1)
rospy.spin()