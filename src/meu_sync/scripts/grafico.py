#!/usr/bin/env python3
import csv
import os
import matplotlib.pyplot as plt

PASTA = os.path.expanduser("~/projetos_ros/dados")
dados = {"ultima": ([], []), "sincronizado": ([], [])}

with open(os.path.join(PASTA, "sync.csv")) as arquivo:
    for linha in csv.DictReader(arquivo):
        tempos, difs = dados[linha["metodo"]]
        tempos.append(float(linha["tempo_s"]))
        difs.append(float(linha["diferenca_ms"]))

fig, (cima, baixo) = plt.subplots(2, 1, figsize=(9, 7))
cores = {"ultima": "tab:orange", "sincronizado": "tab:blue"}

for metodo, (tempos, difs) in dados.items():
    erro = [abs(d) for d in difs]
    media = sum(erro) / len(erro)
    print("%-13s pares: %d   erro medio: %.1f ms   pior: %.1f ms"
          % (metodo, len(difs), media, max(erro)))
    cima.plot(tempos, difs, ".", color=cores[metodo], label=metodo)
    baixo.hist(difs, bins=range(-150, 151, 10), alpha=0.6,
               color=cores[metodo], label=metodo)

cima.axhline(0, color="gray", linewidth=1)
cima.set_xlabel("Tempo (s)")
cima.set_ylabel("Laser - imagem (ms)")
cima.legend()
baixo.set_xlabel("Laser - imagem (ms)")
baixo.set_ylabel("Quantidade de pares")
baixo.legend()

fig.tight_layout()
fig.savefig(os.path.join(PASTA, "sync.png"), dpi=150)
plt.show()