# Projetos de ROS Noetic para iniciantes

Oito projetos práticos em Python para aprender ROS 1 do zero: da primeira tartaruga no turtlesim até a sincronização e a correção de movimento entre uma câmera e um laser.

![Robô desviando de obstáculos no RViz](docs/imagens/robo.png)

## Finalidade

Material de estudo. Cada projeto apresenta conceitos novos do ROS e usa os anteriores. Os robôs e o laser são simulados; o único equipamento necessário é uma webcam, a partir do projeto 4.

| # | Projeto | Pacote | O que ensina |
| --- | --- | --- | --- |
| 1 | Tartaruga desenhista | `meu_desenhista` | Nós, tópicos, parâmetros, launch |
| 2 | Pega-pega entre tartarugas | `meu_pega_pega` | Subscriber, serviços, controle proporcional |
| 3 | Braço robótico em 3D | `meu_braco` | URDF, juntas, RViz |
| 4 | Tartaruga controlada pela webcam | `minha_camera` | Imagens, OpenCV, detecção de cor |
| 5 | Robô que desvia de obstáculos | `meu_robo` | TF, laser, decisão autônoma |
| 6 | Sincronização de câmera e laser | `meu_sync` | `message_filters`, medição de erro |
| 7 | Gravação e repetição de testes | `meu_sync` | `rosbag`, escolha da tolerância |
| 8 | Correção de movimento | `meu_sync` | Interpolação de posição |

## Compatibilidade

| Item | Versão usada |
| --- | --- |
| Sistema operacional | Ubuntu 20.04 (Focal) |
| ROS | ROS 1 Noetic |
| Python | 3.8 |
| OpenCV | 4.2 |

Desenvolvido e testado somente nessa combinação. **Não funciona no ROS 2** sem adaptação. O suporte oficial ao ROS Noetic terminou em maio de 2025.

## Instalação

Com o [ROS Noetic instalado](http://wiki.ros.org/noetic/Installation/Ubuntu), instale as dependências:

```bash
sudo apt update
sudo apt install git python3-opencv python3-numpy python3-matplotlib \
  ros-noetic-desktop-full \
  ros-noetic-joint-state-publisher-gui \
  ros-noetic-teleop-twist-keyboard
```

Baixe e compile. Mantenha a pasta com o nome `projetos_ros`, pois os programas de análise procuram os dados em `~/projetos_ros/dados`:

```bash
git clone https://github.com/sandrocitroen01/projetos_ros.git ~/projetos_ros
cd ~/projetos_ros
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
```

Rode `source ~/projetos_ros/devel/setup.bash` em cada terminal novo.

## Como usar

Encerre um projeto com `Ctrl + C` antes de iniciar o próximo.

### 1. Tartaruga desenhista

```bash
roslaunch meu_desenhista poligono.launch lados:=6 tamanho:=1.5
```

### 2. Pega-pega

```bash
# Terminal 1
roslaunch meu_pega_pega jogo.launch velocidade:=1.0
# Terminal 2: fuja com as setas do teclado
rosrun turtlesim turtle_teleop_key
```

### 3. Braço robótico

```bash
roslaunch meu_braco braco.launch                    # controle com o mouse
roslaunch meu_braco braco.launch automatico:=true   # acena sozinho
```

![Braço robótico no RViz](docs/imagens/braco.png)

### 4. Tartaruga controlada pela webcam

```bash
roslaunch minha_camera camera.launch
```

Mostre um objeto amarelo para a câmera. Acima do centro, a tartaruga anda; abaixo, recua; para os lados, gira. A faixa de cor fica em `COR_MIN` e `COR_MAX`, no arquivo `detector.py`.

### 5. Robô que desvia de obstáculos

```bash
# Terminal 1
roslaunch meu_robo robo.launch
# Terminal 2: piloto automático
rosrun meu_robo piloto.py
```

Para dirigir pelo teclado, troque o piloto por:

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _repeat_rate:=10
```

### 6. Sincronização de câmera e laser

```bash
# Terminal 1: câmera, laser e medidor
roslaunch meu_sync sync.launch
# Terminal 2: grava 60 s em dados/sync.csv e desenha o gráfico
rosrun meu_sync gravador.py
rosrun meu_sync grafico.py
```

Para testar uma tolerância ao vivo, em segundos:

```bash
rosrun meu_sync sincronizador.py _tolerancia:=0.05
```

### 7. Gravação e escolha da tolerância

As gravações não estão no repositório, porque são grandes. Para fazer a sua, com o `sync.launch` e o `piloto.py` rodando:

```bash
mkdir -p ~/projetos_ros/dados
rosbag record --duration=30 -O ~/projetos_ros/dados/cena1.bag \
  /camera/imagem /scan /tf /cmd_vel
```

Depois, com um `roscore` aberto em outro terminal:

```bash
rosrun meu_sync analisador.py
```

### 8. Correção de movimento

Usa a mesma gravação e não precisa de `roscore`:

```bash
rosrun meu_sync corretor.py
```

## Resultados

Medidos com a webcam de um notebook e o laser simulado a 10 leituras por segundo.

### Sincronizar reduz o erro, sobretudo com a câmera lenta

Diferença de tempo entre o laser e a imagem associada a ele, em uma gravação de 60 s por condição:

| Condição | Método | Leituras com par | Erro médio | Pior erro |
| --- | --- | --- | --- | --- |
| Pouca luz (7 a 9 imagens/s) | Última imagem recebida | 600 de 600 | 41.6 ms | 109.2 ms |
| Pouca luz (7 a 9 imagens/s) | Sincronizado, 50 ms | 467 de 600 | 24.8 ms | 50.0 ms |
| Muita luz (11 imagens/s) | Última imagem recebida | 600 de 600 | 24.9 ms | 63.6 ms |
| Muita luz (11 imagens/s) | Sincronizado, 50 ms | 600 de 600 | 22.8 ms | 47.4 ms |

Gráficos: [pouca luz](docs/imagens/sync_pouca_luz.png) e [muita luz](docs/imagens/sync_muita_luz.png).

### 50 ms foi a melhor tolerância

Foi a menor tolerância testada em que todas as leituras do laser tiveram par.

![Erro e aproveitamento por tolerância](docs/imagens/tolerancias.png)

### Corrigir o movimento reduz o pior erro em dez vezes

Distância entre os pontos do laser e a parede ou obstáculo mais próximo:

| | Reto: média | Reto: pior | Girando: média | Girando: pior |
| --- | --- | --- | --- | --- |
| Sem correção | 1.0 cm | 4.2 cm | 2.0 cm | 20.1 cm |
| Com correção | 0.8 cm | 2.0 cm | 0.8 cm | 2.0 cm |

![Pontos do laser sem e com correção](docs/imagens/correcao.png)

### Limitações

- Foi feita uma gravação por condição; não há repetições para estimar a variação.
- O horário da imagem é o da chegada ao programa. O atraso interno da webcam não é medido.
- A posição do robô é perfeita, por ser simulada. Em um robô real, ela tem erro próprio.

## Organização

```
projetos_ros/
├── README.md
├── LICENSE
├── dados/              resultados em CSV
├── docs/imagens/       imagens deste README
└── src/
    ├── meu_desenhista/
    ├── meu_pega_pega/
    ├── meu_braco/
    ├── minha_camera/
    ├── meu_robo/
    └── meu_sync/
```

Dentro de cada pacote: `scripts/` tem os programas em Python, `launch/` inicia vários nós de uma vez, `urdf/` descreve o robô e `rviz/` guarda a configuração da janela 3D.

## Problemas comuns

| Mensagem | Solução |
| --- | --- |
| `package 'meu_...' not found` | `source ~/projetos_ros/devel/setup.bash` |
| `Couldn't find executable` | `chmod +x ~/projetos_ros/src/*/scripts/*.py` |
| `Unable to register with master node` | Abra um `roscore` em outro terminal |
| `Nao consegui abrir a camera` | Feche outros programas que usem a câmera |

## Licença

[MIT](LICENSE)
