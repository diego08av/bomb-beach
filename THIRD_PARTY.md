# Dependências

- CPython 3.12.10: Python Software Foundation License. https://docs.python.org/3.12/license.html . O runtime embutido contém LICENSE.txt.
- pygame 2.6.1 no executável revisado: LGPL-2.1-or-later. https://www.pygame.org/ . O projeto também é compatível com pygame-ce 2.5.8, indicado em requirements.txt. O texto da LGPL está em assets/licenses/LGPL-2.1.txt. Os binários não são modificados.
- SDL e bibliotecas de áudio/imagem distribuídas pelo pygame-ce: licenças dos respectivos autores, conforme o wheel oficial. Código-fonte e instruções de compilação no repositório acima.
- Zig: usado somente para compilação, não é necessário para jogar.

O código Python do jogo está disponível no pacote de código-fonte, separadamente do executável. O build pode ser refeito usando dependências compatíveis e o código fornecido. Os conceitos de referência do usuário não são distribuídos como assets de runtime no executável.

## Música indicada pelo usuário

Bell Marques - Selva Branca - Playback, canal Estação Playbacks: https://www.youtube.com/watch?v=3YVrTDggKxM . Incorporada a pedido de Diego para sua cópia local em `assets/music/theme.ogg`. Metadados e hash em `assets/music/theme-source.json`. A licença de redistribuição não foi verificada; não é uma composição original do projeto.
