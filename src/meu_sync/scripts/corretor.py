#!/usr/bin/env python3
import math
import os
import matplotlib.pyplot as plt
import numpy as np
import rosbag

PASTA = os.path.expanduser("~/projetos_ros/dados")
PAREDE = 4.0
# Use a mesma lista do seu simulador.py
OBSTACULOS = [(2.0, 0.3, 0.4), (-2.0, 1.5, 0.5), (0.5, -2.2, 0.4),
              (-1.8, -1.8, 0.3), (1.2, 2.5, 0.35)]

# 1. Le a gravacao
horas_img, scans, poses = [], [], []
with rosbag.Bag(os.path.join(PASTA, "cena1.bag")) as bag:
    for topico, msg, _ in bag.read_messages(["/camera/imagem", "/scan", "/tf"]):
        if topico == "/camera/imagem":
            horas_img.append(msg.header.stamp.to_sec())
        elif topico == "/scan":
            scans.append(msg)
        else:
            for t in msg.transforms:
                if t.child_frame_id == "base_link":
                    p, r = t.transform.translation, t.transform.rotation
                    poses.append([t.header.stamp.to_sec(), p.x, p.y,
                                  2 * math.atan2(r.z, r.w)])

horas_img = np.array(horas_img)
poses = np.array(poses)
poses[:, 3] = np.unwrap(poses[:, 3])     # evita o salto de 180 para -180


def pose_em(hora):
    """Posicao do robo em qualquer instante, entre duas medidas."""
    return [np.interp(hora, poses[:, 0], poses[:, i]) for i in (1, 2, 3)]


def no_mapa(scan, pose):
    """Coloca os pontos do laser no mapa, com o robo na pose dada."""
    x, y, theta = pose
    dist = np.array(scan.ranges)
    ang = scan.angle_min + np.arange(len(dist)) * scan.angle_increment
    ok = np.isfinite(dist)
    px = 0.12 + dist[ok] * np.cos(ang[ok])      # o laser fica 12 cm a frente
    py = dist[ok] * np.sin(ang[ok])
    return (x + px * math.cos(theta) - py * math.sin(theta),
            y + px * math.sin(theta) + py * math.cos(theta))


def distancia_real(px, py):
    """Distancia (cm) de cada ponto ate a parede ou cilindro mais perto."""
    opcoes = [abs(PAREDE - abs(px)), abs(PAREDE - abs(py))]
    for ox, oy, raio in OBSTACULOS:
        opcoes.append(abs(np.hypot(px - ox, py - oy) - raio))
    return 100 * np.min(opcoes, axis=0)


# 2. Compara os dois jeitos, laser por laser
pontos = {"sem correcao": [], "com correcao": []}
erros = {"sem correcao": {"reto": [], "girando": []},
         "com correcao": {"reto": [], "girando": []}}

for scan in scans:
    hora_laser = scan.header.stamp.to_sec()
    hora_foto = horas_img[np.argmin(abs(horas_img - hora_laser))]
    if min(hora_laser, hora_foto) < poses[0, 0] + 0.1 or \
       max(hora_laser, hora_foto) > poses[-1, 0] - 0.1:
        continue

    giro = abs(pose_em(hora_laser + 0.05)[2] - pose_em(hora_laser - 0.05)[2])
    modo = "girando" if giro > 0.02 else "reto"

    # Sem correcao: finge que o laser foi lido na hora da foto
    # Com correcao: usa a posicao do robo na hora do laser
    for nome, hora in (("sem correcao", hora_foto), ("com correcao", hora_laser)):
        px, py = no_mapa(scan, pose_em(hora))
        pontos[nome].append((px, py))
        erros[nome][modo].extend(distancia_real(px, py))

# 3. Resultado
print("                 andando reto        girando")
print("                 media   pior        media   pior")
for nome, e in erros.items():
    print("%-14s %5.1f  %5.1f cm    %5.1f  %5.1f cm" % (
        nome, np.mean(e["reto"]), np.max(e["reto"]),
        np.mean(e["girando"]), np.max(e["girando"])))

fig, eixos = plt.subplots(1, 2, figsize=(12, 7), sharex=True, sharey=True)
for eixo, (nome, lista) in zip(eixos, pontos.items()):
    for px, py in lista:
        eixo.plot(px, py, ".", color="tab:red", markersize=2)
    for ox, oy, raio in OBSTACULOS:
        eixo.add_patch(plt.Circle((ox, oy), raio, color="orange", alpha=0.4))
    eixo.add_patch(plt.Rectangle((-4, -4), 8, 8, fill=False))
    eixo.set_title(nome)
    eixo.set_xlabel("x (m)")
    eixo.set_aspect("equal")
eixos[0].set_ylabel("y (m)")
fig.tight_layout()
fig.savefig(os.path.join(PASTA, "correcao.png"), dpi=150)
plt.show()