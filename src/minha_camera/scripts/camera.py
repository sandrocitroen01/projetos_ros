#!/usr/bin/env python3
import cv2
import rospy
from cv_bridge import CvBridge
from sensor_msgs.msg import Image

rospy.init_node("camera")
pub = rospy.Publisher("/camera/imagem", Image, queue_size=1)
ponte = CvBridge()

captura = cv2.VideoCapture(0)
if not captura.isOpened():
    rospy.logerr("Nao consegui abrir a camera")

taxa = rospy.Rate(20)
while not rospy.is_shutdown() and captura.isOpened():
    ok, quadro = captura.read()
    hora = rospy.Time.now()
    if ok:
        quadro = cv2.resize(quadro, (640, 480))
        quadro = cv2.flip(quadro, 1)
        msg = ponte.cv2_to_imgmsg(quadro, "bgr8")
        msg.header.stamp = hora
        msg.header.frame_id = "camera"
        pub.publish(msg)
    taxa.sleep()

captura.release()