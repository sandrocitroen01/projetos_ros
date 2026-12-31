#!/usr/bin/env python3
import cv2
import numpy as np
import rospy
from cv_bridge import CvBridge
from geometry_msgs.msg import Point
from sensor_msgs.msg import Image

# Faixa do amarelo: [H, S, V]
COR_MIN = np.array([18, 40, 120])
COR_MAX = np.array([38, 255, 255])

ponte = CvBridge()


def recebe_imagem(msg):
    quadro = ponte.imgmsg_to_cv2(msg, "bgr8")

    # Balanco de branco: tira o tom azulado da camera
    media = quadro.mean(axis=(0, 1))
    quadro = np.clip(quadro * (media.mean() / media), 0, 255).astype(np.uint8)

    hsv = cv2.cvtColor(quadro, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[240, 320]

    mascara = cv2.inRange(hsv, COR_MIN, COR_MAX)
    contornos, _ = cv2.findContours(
        mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contornos:
        maior = max(contornos, key=cv2.contourArea)
        if cv2.contourArea(maior) > 800:
            (cx, cy), raio = cv2.minEnclosingCircle(maior)
            pos = Point()
            pos.x = (cx - 320) / 320
            pos.y = (240 - cy) / 240
            pub_posicao.publish(pos)
            cv2.circle(quadro, (int(cx), int(cy)), int(raio), (0, 255, 0), 3)

    cv2.drawMarker(quadro, (320, 240), (255, 0, 0), cv2.MARKER_CROSS, 30, 2)
    cv2.putText(quadro, "HSV: %d %d %d" % (h, s, v), (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    pub_imagem.publish(ponte.cv2_to_imgmsg(quadro, "bgr8"))


rospy.init_node("detector")
pub_posicao = rospy.Publisher("/objeto", Point, queue_size=1)
pub_imagem = rospy.Publisher("/camera/marcada", Image, queue_size=1)
rospy.Subscriber("/camera/imagem", Image, recebe_imagem,
                 queue_size=1, buff_size=2**24)
rospy.spin()