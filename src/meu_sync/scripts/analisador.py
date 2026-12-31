#!/usr/bin/env python3
import os
import message_filters
import matplotlib.pyplot as plt
import rosbag
import rospy

PASTA = os.path.expanduser("~/projetos_ros/dados")
TOLERANCIAS = [10, 20, 30, 40, 50, 60, 80, 100, 150]   # ms


def diferenca(imagem, scan):
    return (scan.header.stamp - imagem.header.stamp).to_sec() * 1000


def erro_medio(difs):
    return sum(abs(d) for d in difs) / len(difs)


def sincroniza(mensagens, tolerancia):
    difs = []
    entrada_imagem = message_filters.SimpleFilter()
    entrada_scan = message_filters.SimpleFilter()
    sync = message_filters.ApproximateTimeSynchronizer(
        [entrada_imagem, entrada_scan], queue_size=10, slop=tolerancia / 1000)
    sync.registerCallback(lambda img, scan: difs.append(diferenca(img, scan)))

    for topico, msg in mensagens:
        if topico == "/camera/imagem":
            entrada_imagem.signalMessage(msg)
        else:
            entrada_scan.signalMessage(msg)
    return difs


rospy.init_node("analisador")

# 1. Le a gravacao inteira
print("Lendo a gravacao...")
mensagens = []
with rosbag.Bag(os.path.join(PASTA, "cena1.bag")) as bag:
    for topico, msg, _ in bag.read_messages(["/camera/imagem", "/scan"]):
        if topico == "/camera/imagem":
            msg.data = b""      # so precisamos do horario; economiza memoria
        mensagens.append((topico, msg))
imagens = [m for t, m in mensagens if t == "/camera/imagem"]
scans = [m for t, m in mensagens if t == "/scan"]
print("%d imagens e %d leituras do laser\n" % (len(imagens), len(scans)))

# 2. O melhor possivel: a imagem mais proxima de cada laser
melhor = [min((diferenca(i, s) for i in imagens), key=abs) for s in scans]

# 3. Testa cada tolerancia sobre os mesmos dados
print("tolerancia   pares      erro medio   pior")
erros, aproveitamento = [], []
for tol in TOLERANCIAS:
    difs = sincroniza(mensagens, tol)
    erros.append(erro_medio(difs) if difs else float("nan"))
    aproveitamento.append(100 * len(difs) / len(scans))
    pior = max(abs(d) for d in difs) if difs else float("nan")
    print("%6d ms    %3d (%3.0f%%)   %5.1f ms    %5.1f ms"
          % (tol, len(difs), aproveitamento[-1], erros[-1], pior))
print("mais proxima %3d (100%%)   %5.1f ms    %5.1f ms"
      % (len(melhor), erro_medio(melhor), max(abs(d) for d in melhor)))

# 4. Grafico
fig, (cima, baixo) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
cima.plot(TOLERANCIAS, erros, "o-", label="sincronizador")
cima.axhline(erro_medio(melhor), color="gray", linestyle="--",
             label="imagem mais proxima")
cima.set_ylabel("Erro medio (ms)")
cima.set_ylim(bottom=0)
cima.legend()
baixo.plot(TOLERANCIAS, aproveitamento, "o-")
baixo.set_ylabel("Leituras do laser com par (%)")
baixo.set_xlabel("Tolerancia (ms)")
baixo.set_ylim(0, 105)
fig.tight_layout()
fig.savefig(os.path.join(PASTA, "tolerancias.png"), dpi=150)
plt.show()