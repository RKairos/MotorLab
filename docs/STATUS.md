# MotorLab 0.2.4 — categorias da aba Motor

Base 5bcd2f1. MainWindow monta as abas Grão, Motor e Foguete. Na aba Motor,
CategoryPanel associa um QComboBox a um QStackedWidget. Cada página é criada
uma única vez. O primeiro item, Sólido, recebe o adaptador OpenMotorTab
existente. Híbrido e Líquido recebem apenas um QLabel centralizado.

O painel genérico não importa o openMotor. A janela continua a encaminhar
atualizações do projeto diretamente aos componentes que recebem esses dados.
Essa separação corrige a falha de inicialização observada na primeira execução
dos testes, quando o painel genérico recebia uma chamada indevida a refresh.
A seleção é local à janela. O formato dos arquivos, o tratamento de erros
da aplicação, as dependências e o código externo permanecem inalterados.

### Validação da versão 0.2.4 no Windows

- 20 testes Python e 9 no pacote Windows passaram. O teste de categorias
  verifica a página inicial, os avisos, a identidade das páginas após voltar
  de outras abas e o indicador de alterações do projeto.
- A matriz de layout Python passou em 1366×768, 1920×1080 e 2560×1440
  com fatores Qt de 100%, 125% e 150%. São dimensões e escalas simuladas.
- Com escala nativa de 150%, o diagnóstico Python verificou o seletor e os
  controles internos com Projeto aberto, fechado e alargado, janela movida,
  maximizada e restaurada. As medições incluem um painel fictício e a
  integração. Os testes não avaliam algoritmos nem resultados físicos.
- O executável instalado repetiu essa matriz de janelas. Nas duas execuções,
  as 41 medições, incluindo 12 do seletor, tiveram desvio horizontal de até
  1 pixel físico. As 36 verificações de abertura, recuperação e foco de
  diálogos passaram. Permanecem avisos Qt de layout em MotorEditor e ajuste
  de geometria em Preferências. Nenhuma exceção foi registrada nos testes finais.
- O atalho existente abriu a instalação paralela com --test-startup e saída zero.

## Histórico de 0.2.3 — auditoria de 16/12/2026

A [validação gráfica e de infraestrutura](VALIDATION_OPENMOTOR.md) registra
as dependências, os testes no Windows, as capturas e as limitações. As abas
continuam Grão, Motor e Foguete. A revisão preserva o openMotor 0.6.2 externo.

O JSON v2 continua compatível com v1. Referências relativas passam a usar a
pasta do JSON como base. O painel Projeto e as opções de grade são restaurados
por usuário. O instalador aceita -SideBySide para preservar sessões em uso.
A integração mantém seu próprio documento, separado dos projetos JSON.

## Histórico de 0.2.2 — revisão de janelas de 16/12/2026

A base local e remota era c624a89. As abas permanecem Grão, Motor e Foguete.
A versão aparece no canto inferior direito.

## Estado da aplicação

- app.py inicia a janela principal com três abas. O editor também inicia
  sem a pasta externa. O pacote Windows inclui a janela externa.
- Grão usa grain.py e canvas.py para editar círculos e polígonos independentes.
  geometry.py valida limites e vértices. As propriedades precisam ser aplicadas
  e o desenho concluído. Rascunhos continuam fora do arquivo.
- project.py lê v1 e v2 e grava JSON v2 por substituição atômica. Não houve
  alteração de esquema. O projeto contém nome, descrição, referências e formas.
- A aba Motor hospeda um documento independente. Foguete exibe caminhos.
  Não há sincronização de geometria, importação de resultados nem gráficos
  próprios do MotorLab.

## Comparação com o original

O openMotor 0.6.2 vem da branch staging em dcc7fd62045d55036451b833f60e16a786f4685d.
O Git externo estava limpo. Os 14 módulos gerados a partir dos formulários .ui
coincidiram linha por linha com a saída de PyQt6.uic 6.12.0. A pasta external
continua fora do repositório do MotorLab.

- ab6c9ba registrou a inicialização da QApplication externa, a adaptação do
  caminho para recursos, o encaixe da janela com rolagem e o vínculo do
  comando de saída e da verificação de alterações pendentes à janela principal.
- dbef7c1 incluiu o carregamento no executável, o modo sem integração,
  a eliminação de atalhos duplicados e as confirmações separadas ao fechar.
- c624a89 reduziu mínimos, separou a rolagem do gráfico e dos campos,
  moveu os botões para fora da rolagem e vinculou três diálogos à página.
  A QMainWindow já exibida pelo construtor externo ainda era convertida
  em Qt.Widget e inserida no layout.
- A versão 0.2.2 mantém uma QApplication. A janela externa fica oculta
  como controladora. A barra de menus é transferida para o layout da aba e
  takeCentralWidget transfere o conteúdo. Os controles, ações e conexões
  originais são reutilizados. A adaptação não altera o código externo.

### Deslocamento dos menus

A antiga janela já tinha uma janela nativa quando mudava de hierarquia.
Na versão incorporada, mapToGlobal no controle divergia do cálculo pela
janela principal. O problema também ocorreu com uma janela fictícia sem
biblioteca externa. O controle mudava de lugar com o painel, mas o popup
usava uma origem global incorreta. A nova hierarquia elimina esse intermediário.

Medições do mesmo ensaio a 150%, com a janela posicionada próximo de (140, 60).
Valores em pixels físicos do Windows, medidos via ClientToScreen e GetWindowRect.
O sinal negativo indica deslocamento à esquerda.

| Janela | Desvio do menu | Desvio da lista |
|---|---:|---:|
| Original | 0 | 0 |
| 0.2.1, Projeto aberto | -210 | -209 |
| 0.2.1, Projeto fechado | -210 | -209 |
| 0.2.2, Projeto aberto | 0 | 1 |
| 0.2.2, Projeto fechado | 0 | 1 |

O painel não era a única condição. Mover a janela e alternar monitores
também alterava o erro. Nenhuma compensação fixa foi adicionada.

### Capturas com controles fictícios

As imagens combinam capturas dos widgets da aplicação e dos popups nas
coordenadas globais medidas, sem incluir outros programas. As medidas nativas
independem da composição das imagens.

| Situação | Arquitetura anterior | Arquitetura 0.2.2 |
|---|---|---|
| Menu com Projeto aberto | [Antes](interface-022/antes-aberto-menu.png) | [Depois](interface-022/depois-aberto-menu.png) |
| Lista com Projeto fechado | [Antes](interface-022/antes-fechado-lista.png) | [Depois](interface-022/depois-fechado-lista.png) |

### Diálogos

A primeira abertura do Propellant Editor funcionou no ensaio anterior à
correção. Foi possível reproduzir a janela invisível ao minimizar e clicar
de novo e ao recuperar uma posição fora da tela. O botão disparava em
pressed e show() não restaurava a instância existente. A versão atual usa
clicked e dá à janela principal a propriedade do diálogo. O botão e a ação
de menu compartilham o mesmo apresentador. Ao reabrir, ele restaura a janela
minimizada, verifica a área disponível, eleva e ativa a instância. Preferências
e Sobre usam o mesmo mecanismo. Nenhuma edição de dados foi necessária.

### Compatibilidade e avisos

O requirements.txt externo fixa PyQt6 6.7.1 e seu pyproject.toml aceita
PyQt6 >= 6.7.1. Original e integração foram comparados no mesmo ambiente
Windows x64 com Python 3.13.15, Qt e PyQt 6.12.0. O erro foi reproduzido
alterando a hierarquia no mesmo runtime. Não foi feito ensaio com Qt 6.7.1.

O original e a incorporação emitem um aviso de segundo layout em MotorEditor.
O formulário gerado tenta criar um layout onde o widget já instalou outro.
Esse aviso continua registrado. O Windows também ajustou algumas geometrias
durante troca de DPI e deslocamento proposital para fora da tela. O PyInstaller
avisou sobre scipy.special._cdflib ausente. Não se validaram cálculos externos.

## Verificação da versão instalada

Os comandos estão no [README](../README.md). A suíte unittest passou em
16/16 testes, as oito importações locais funcionaram e pip check não encontrou
conflitos. Os oito cenários de --test-ui passaram na instalação. Os testes de
posicionamento são separados e podem ser repetidos com --test-windows.

| Sessão | Menus e listas | Maior desvio horizontal físico |
|---|---:|---:|
| Executável em dist, monitor a 100% | 29/29 | 0 px |
| Python, escala efetiva Qt de 125% | 29/29 | 1 px |
| Executável instalado, monitor a 150% | 29/29 | 1 px |

Cada execução mede uma janela fictícia e a interface incorporada. A sequência
abre, fecha e alarga Projeto, move, maximiza e restaura a janela e alterna as
três abas. O diagnóstico inclui os cinco menus superiores e as duas listas
principais de Motor. O intervalo vertical máximo observado foi de uma unidade
lógica, com abertura acima ou abaixo do controle conforme o espaço disponível.
Nas seis condições, a janela fictícia e Propellant Editor foram abertas e
recuperadas após minimização e deslocamento para fora da tela. Foram verificados
o proprietário nativo, o centro no monitor esperado e a ativação pelo Qt e
GetActiveWindow. Preferências e Sobre também foram abertos.

Um ensaio preliminar recebeu coordenadas de uma janela minimizada durante a
captura. Foi interrompido e repetido com verificações do estado da janela e
limite de área para as capturas. Os números da tabela consideram apenas
as execuções completas. Não foram alteradas configurações do Windows.

A instalação fica em %LOCALAPPDATA%\Programs\MotorLab\MotorLab.exe. O atalho
preservou o hash e abriu a versão 0.2.2, confirmada pela API de acessibilidade
do Windows. A cópia instalada e a saída do PyInstaller têm o mesmo SHA-256
`5AFBF333227B5F87A37514FA682D5F1D6E74C7C907DB9FC526BA78D20F7D0B33`.
O backup local fica em MotorLab-backup-20261216-054423 na pasta Programs.
As evidências locais estão em %LOCALAPPDATA%\MotorLab\Validacao-0.2.2.

## Escopo

- app.py inicia o modo de diagnóstico e registra exceções e mensagens Qt.
- motorLab/presentation.py transfere widgets e gerencia a ativação dos diálogos.
- motorLab/tabs/openmotor.py adapta a apresentação e reconecta as ações.
- motorLab/window.py define o proprietário dos diálogos e a versão.
- tests/check_windows.py mede os popups e testa a recuperação de janelas.
- tests/test_ui.py verifica a nova hierarquia. README.md, docs/STATUS.md e
  docs/interface-022 documentam a revisão.

Não foram testados todos os submenus, o conteúdo de todos os diálogos, o
foco global quando outro aplicativo está em primeiro plano nem os cálculos.
Os seletores de arquivos da suíte de regressão usam caminhos temporários.
A primeira abertura do diálogo não falhou na comparação, portanto os casos
reproduzidos não explicam necessariamente todos os relatos de janela ausente.
