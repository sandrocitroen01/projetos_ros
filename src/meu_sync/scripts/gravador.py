#!/usr/bin/env python3
import csv
import os
import message_filters
import rospy
from sensor_msgs.msg import Image, LaserScan

ARQUIVO = os.path.expanduser("~/projetos_ros/dados/sync.csv")
linhas = []
ultima_imagem = None


def anota(metodo, imagem, scan):
    t = scan.header.stamp.to_sec() - inicio
    dif = (scan.header.stamp - imagem.header.stamp).to_sec() * 1000
    linhas.append([metodo, round(t, 4), round(dif, 2)])


def recebe_imagem(msg):
    global ultima_imagem
    ultima_imagem = msg


def recebe_scan(msg):
    if ultima_imagem is not None:
        anota("ultima", ultima_imagem, msg)


def recebe_par(imagem, scan):
    anota("sincronizado", imagem, scan)


rospy.init_node("gravador")
inicio = rospy.Time.now().to_sec()
tolerancia = rospy.get_param("~tolerancia", 0.05)

sub_imagem = message_filters.Subscriber("/camera/imagem", Image,
                                        queue_size=1, buff_size=2**24)
sub_scan = message_filters.Subscriber("/scan", LaserScan, queue_size=1)
sub_imagem.registerCallback(recebe_imagem)
sub_scan.registerCallback(recebe_scan)

sync = message_filters.ApproximateTimeSynchronizer(
    [sub_imagem, sub_scan], queue_size=10, slop=tolerancia)
sync.registerCallback(recebe_par)

rospy.loginfo("Gravando por 60 segundos...")
rospy.sleep(60)

os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
with open(ARQUIVO, "w", newline="") as arquivo:
    escritor = csv.writer(arquivo)
    escritor.writerow(["metodo", "tempo_s", "diferenca_ms"])
    escritor.writerows(linhas)
rospy.loginfo("%d linhas salvas em %s", len(linhas), ARQUIVO)