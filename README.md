# Bomb Beach
### Cocos-bomba, explosões em cadeia e uma praia pequena demais para todo mundo.

Um jogo de arena em **Python e Pygame**, para enfrentar bots ou desafiar outra pessoa no mesmo teclado. Abra caminho pelas caixas, pegue melhorias e encontre uma saída antes de acender o próximo coco.

![Partida de Bomb Beach na arena tropical](docs/images/arena-praia.png)
*Arena Praia: caixas, corredores e adversários disputando o mesmo espaço.*

<details>
<summary>Navegar pelo README</summary>

- [Sua primeira partida](#sua-primeira-partida)
- [Duas atmosferas, a mesma disputa](#duas-atmosferas-a-mesma-disputa)
- [Controles](#controles)
- [O que acontece dentro da arena](#o-que-acontece-dentro-da-arena)
- [Itens e habilidades](#itens-e-habilidades)
- [Monte uma partida para cada ocasião](#monte-uma-partida-para-cada-ocasião)
- [Uma sequência para testar as regras](#uma-sequência-para-testar-as-regras)
- [Organização do código](#organização-do-código)
- [Instalação: dúvidas comuns](#instalação-dúvidas-comuns)
- [Jogar pelo código](#jogar-pelo-código)
- [Créditos](#créditos)

</details>

## Sua primeira partida

1. Selecione **JOGAR** e configure os participantes e as regras.
2. Escolha o cenário **Praia** ou **Festival**.
3. Inicie a partida e confirme os personagens.
4. Exploda caixas para abrir caminhos e encontrar itens.
5. Use o alcance e as reações em cadeia para encurralar os adversários.

**Uma jogada para experimentar:** coloque uma bomba junto a uma caixa e recue para um corredor lateral. Depois, experimente atingir outra bomba com a explosão. A reação em cadeia antecipa a detonação — inclusive quando você ainda está por perto.

## Duas atmosferas, a mesma disputa

![Partida no cenário Festival durante um luau noturno](docs/images/arena-festival.png)
*Festival: luau noturno, iluminação e uma nova ambientação para a arena.*

| Escolha | O que muda |
| --- | --- |
| Solo ou dois jogadores | Bots ou disputa local no mesmo teclado |
| Regra clássica | Uma vida por personagem |
| Regra de três vidas | Mais oportunidades para sobreviver |
| Itens | Capacidade de bombas, alcance, velocidade, escudo e cura conforme a regra |
| Personagens | Seleção reaproveitada nas próximas partidas |

Explosões se espalham em cruz. Paredes bloqueiam o fogo e caixas interrompem o alcance. **Sua própria bomba também pode atingir você.** Caranguejos têm uma vida em todas as regras.

## Controles

| Ação | Jogador 1 | Jogador 2 |
| --- | --- | --- |
| Movimento | WASD | Setas |
| Soltar bomba | Espaço | Enter |
| Bomba em linha | E ou mouse direito | Ctrl direito |
| Pausar | Esc | Esc |

Movimento e bomba podem ser alterados nas configurações. A pausa interrompe o andamento da partida.

## O que acontece dentro da arena

```mermaid
flowchart LR
    A["Configurar partida"] --> B["Escolher personagens"]
    B --> C["Abrir caminhos"]
    C --> D["Coletar melhorias"]
    D --> E["Disputar a rodada"]
    E --> F{"Fim da disputa?"}
    F -->|Não| C
    F -->|Sim| G["Resultado"]
```

### Entenda a explosão antes de correr

A arena utiliza uma grade. Ao explodir, a bomba projeta fogo para cima, baixo, esquerda e direita, limitado pelo alcance e pelos obstáculos.

```text
Legenda: # parede   C caixa   O bomba   + área atingida

      +
      +
  + + O + C
      +
      #

A parede bloqueia o fogo.
A caixa recebe a explosão e interrompe sua propagação.
Outra bomba atingida pode iniciar uma reação em cadeia.
```

O esquema ilustra as regras; não é um mapa fixo da partida. **Ficar atrás da primeira caixa não é o mesmo que permanecer no corredor depois que ela for destruída.**

### Saída primeiro, bomba depois

Uma bomba ocupa uma célula da arena. Depois de sair da célula onde a colocou, você pode perder a possibilidade de atravessá-la novamente. Planeje a rota de fuga antes de fechar um corredor.

O alcance aumentado também altera o espaço perigoso. Uma estratégia que funcionava antes de pegar uma melhoria pode deixar de funcionar na próxima explosão.

## Itens e habilidades

| Item | Como muda a partida |
| --- | --- |
| Coco extra | Aumenta a capacidade de bombas simultâneas |
| Chama tropical | Aumenta o alcance |
| Chinelo veloz | Melhora a movimentação |
| Escudo de concha | Absorve um dano com o escudo |
| Boia protetora | Concede imunidade temporária |
| Estrela-do-mar | Acrescenta pontos |
| Água de coco | Recupera uma vida, respeitando o limite da regra |
| Relógio de areia | Acrescenta tempo à rodada |
| Supercoco | Alcance ampliado temporariamente |
| Passos leves | Recurso temporário de passagem |
| Bomba em linha | Libera a colocação de bombas em sequência |

A **bomba em linha depende de adquirir a habilidade** e de ter capacidade disponível. Apertar a tecla antes disso não deve ser interpretado como falha no controle.

Os itens alteram suas opções durante a rodada. Observe o HUD para acompanhar vidas, capacidade e alcance.

## Monte uma partida para cada ocasião

### Quero aprender a jogar

Comece solo contra bots, com três vidas. Use as primeiras rodadas para entender alcance, colisões e tempo de fuga. Priorize abrir espaço em vez de se aproximar imediatamente dos adversários.

### Quero um duelo no sofá

Configure dois jogadores no mesmo teclado. Cada pessoa escolhe seu personagem e usa o conjunto de controles correspondente. A disputa é local; não há conexão multiplayer pela internet.

### Quero uma rodada mais tensa

Experimente a regra clássica de uma vida. Um único erro pode encerrar sua participação na rodada. Procure observar as bombas dos adversários e o risco de reações em cadeia.

Além do cenário e das vidas, a configuração da partida inclui duração, rodadas, bots e dificuldade.

## Uma sequência para testar as regras

1. Coloque uma bomba próxima de uma caixa e recue para uma área protegida.
2. Observe onde a explosão termina e o que acontece com a caixa.
3. Colete uma melhoria e confira a alteração no HUD.
4. Quando houver espaço, experimente uma sequência de bombas.
5. Pause e confira que o andamento da partida fica interrompido.
6. Termine a rodada para conhecer a tela de resultado.

Esse roteiro ajuda a reconhecer o comportamento do jogo antes de buscar a vitória.

## Organização do código

```text
main.py              Entrada do jogo
core/
├─ app.py            Ciclo principal, eventos e navegação
├─ model.py          Simulação da arena e regras
├─ screens.py        Telas e menus
├─ art.py            Recursos visuais
├─ audio.py          Áudio
└─ bitmap_font.py    Fonte gráfica

assets/              Arte, sons e licenças
tests/               Testes de regras e integração
tools/               Ferramentas auxiliares e distribuição
```

A simulação em `core/model.py` é separada da renderização. Ela representa personagens, bombas, chamas, caixas e itens. Essa separação permite verificar as regras sem depender de uma partida controlada manualmente.

## Instalação: dúvidas comuns

| Situação | Como resolver ou conferir |
| --- | --- |
| `py` não é reconhecido | Confira a instalação do Python e seu inicializador no Windows |
| Pygame não foi encontrado | Instale as dependências com o mesmo Python usado para abrir o jogo |
| O jogo abre e fecha rapidamente | Execute `main.py` pelo terminal para ler a mensagem |
| Não há áudio | Confira as configurações do jogo e o dispositivo de saída |
| A bomba em linha não funciona | Confira habilidade adquirida e bombas disponíveis |
| A explosão me atingiu | As bombas também causam dano ao próprio jogador |

**Reinstalação:** código, dependências e preferências são partes diferentes. As preferências ficam no diretório informado abaixo, fora dos arquivos-fonte.

## Jogar pelo código

Requer **Python 3.12**, interface gráfica e áudio. No PowerShell:

```powershell
git clone https://github.com/diego08av/bomb-beach.git
cd bomb-beach
```

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

As dependências incluem **pygame-ce 2.5.8**. As preferências ficam em `%APPDATA%/BombBeach/save.json`. O executável Windows é distribuído separadamente.

<details>
<summary>Desenvolvimento e versão Windows</summary>

```powershell
python -m unittest discover -s tests -v
```

O arquivo `Gerar_EXE_Windows.bat` prepara a distribuição para Windows.

</details>

## Créditos

As imagens acima são capturas de partidas do projeto. Consulte [THIRD_PARTY.md](THIRD_PARTY.md) para atribuições dos recursos. Trilha, imagens e demais recursos de terceiros mantêm os direitos de seus titulares.
