#!/usr/bin/env python3
import math
import rospy
from turtlesim.msg import Pose
from turtlesim.srv import Spawn, SetPen, TeleportAbsolute
from geometry_msgs.msg import Twist

poses = {}


def recebe_jogador(msg):
    poses["jogador"] = msg


def recebe_cacadora(msg):
    poses["cacadora"] = msg


rospy.init_node("cacadora")

# Cria a segunda tartaruga
rospy.wait_for_service("/spawn")
criar = rospy.ServiceProxy("/spawn", Spawn)
criar(1.0, 1.0, 0.0, "cacadora")

# Pinta o rastro dela de vermelho
rospy.wait_for_service("/cacadora/set_pen")
caneta = rospy.ServiceProxy("/cacadora/set_pen", SetPen)
caneta(255, 0, 0, 3, 0)

rospy.Subscriber("/turtle1/pose", Pose, recebe_jogador)
rospy.Subscriber("/cacadora/pose", Pose, recebe_cacadora)
pub = rospy.Publisher("/cacadora/cmd_vel", Twist, queue_size=10)
teleporte = rospy.ServiceProxy("/cacadora/teleport_absolute", TeleportAbsolute)

velocidade = rospy.get_param("~velocidade", 1.0)
inicio = rospy.Time.now()
recorde = 0.0

taxa = rospy.Rate(20)
while not rospy.is_shutdown():
    if "jogador" in poses and "cacadora" in poses:
        dx = poses["jogador"].x - poses["cacadora"].x
        dy = poses["jogador"].y - poses["cacadora"].y
        distancia = math.hypot(dx, dy)

        if distancia < 0.5:
            tempo = (rospy.Time.now() - inicio).to_sec()
            recorde = max(recorde, tempo)
            rospy.logwarn("PEGOU! Tempo: %.1f s  Recorde: %.1f s", tempo, recorde)

            pub.publish(Twist())
            x = 1.0 if poses["jogador"].x > 5.5 else 10.0
            y = 1.0 if poses["jogador"].y > 5.5 else 10.0
            teleporte(x, y, 0.0)
            rospy.sleep(1.0)
            inicio = rospy.Time.now()
        else:
            desejado = math.atan2(dy, dx)
            erro = desejado - poses["cacadora"].theta
            erro = math.atan2(math.sin(erro), math.cos(erro))

            msg = Twist()
            msg.linear.x = velocidade
            msg.angular.z = 4.0 * erro
            pub.publish(msg)
    taxa.sleep()