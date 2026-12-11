# Bomb Beach

Jogo de arena em Python e Pygame, com temática de praia, cocos-bomba, personagens selecionáveis e partidas locais.

## Recursos

- Partidas solo contra bots e multiplayer local para dois jogadores.
- Cenários Praia e Festival, com luau noturno.
- Regras clássica e de três vidas.
- Bombas em cadeia, itens, escudos e melhorias.
- Seleção persistente de personagens e configurações de áudio, vídeo e teclas.
- Menus e telas de resultado em pixel art.

## Executar pelo código

Requer Python e um ambiente com suporte gráfico e áudio.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

A versão compilada para Windows é distribuída separadamente; o repositório contém o código-fonte.

## Controles

| Ação | Jogador 1 | Jogador 2 |
| --- | --- | --- |
| Movimento | WASD | Setas |
| Bomba | Espaço | Enter |
| Bomba em linha | E ou mouse direito | Ctrl direito |
| Pausa | Esc | Esc |

Movimento e bomba podem ser alterados nas configurações. As preferências ficam em `%APPDATA%/BombBeach/save.json`.

## Regras

Explosões se propagam em cruz. Paredes bloqueiam o fogo, caixas interrompem o alcance e bombas atingidas detonam em cadeia. O fogo também atinge quem colocou a bomba. Caranguejos possuem uma vida em todas as regras.

## Desenvolvimento

```powershell
python -m unittest discover -s tests -v
```

`Gerar_EXE_Windows.bat` prepara a distribuição Windows.

## Créditos e recursos

Consulte [THIRD_PARTY.md](THIRD_PARTY.md) para recursos de terceiros. A trilha e demais recursos mantêm os direitos de seus respectivos titulares. A referência de mecânica é [Bomberman Wiki](https://bomberman.fandom.com/pt-br/wiki/Bomba).
