# Bomb Beach
### Cocos-bomba, explosões em cadeia e uma praia pequena demais para todo mundo.

Um jogo de arena em **Python e Pygame**, para enfrentar bots ou desafiar outra pessoa no mesmo teclado. Abra caminho pelas caixas, pegue melhorias e encontre uma saída antes de acender o próximo coco.

![Partida de Bomb Beach na arena tropical](docs/images/arena-praia.png)
*Arena Praia: caixas, corredores e adversários disputando o mesmo espaço.*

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

## Jogar pelo código

Requer **Python 3.12**, interface gráfica e áudio. No PowerShell:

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
