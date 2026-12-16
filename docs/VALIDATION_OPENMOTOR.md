# Auditoria da integração gráfica do MotorLab 0.2.3

Avaliação de 16/12/2026 no Windows 11 x64, com Python 3.13.15 e PyQt6/Qt 6.12.0.
A base auditada foi [5f71073](https://github.com/RKairos/MotorLab/commit/5f7107348d187c3caad8525cf9d61b032ec2d1f3),
versão 0.2.2. A instalação e os testes posteriores correspondem à correção 0.2.3.

O objetivo foi testar apresentação, arquivos, inicialização e encerramento.
O relato do usuário de que viu resultados e alertas motivou a revisão.
A tabela, o gráfico e as mensagens desta auditoria usam exemplos inertes.
Nenhum resultado físico foi validado.

## Arquitetura e origem

O original é [openMotor 0.6.2](https://github.com/reilleya/openMotor/tree/dcc7fd62045d55036451b833f60e16a786f4685d)
na revisão dcc7fd62045d55036451b833f60e16a786f4685d da branch staging. Não havia
alterações rastreadas nem arquivos novos fora dos padrões ignorados no Git
externo. Os 14 módulos gráficos gerados coincidiram linha a linha com a saída
de PyQt6.uic para os formulários .ui. Nenhum arquivo externo foi editado.

1. app.py cria uma única QApplication. motorLab/openmotor_runtime.py carrega o
   módulo externo por arquivo no desenvolvimento e pelo pacote no executável.
   O caminho de recursos é ajustado durante a construção e restaurado em finally.
2. A janela externa já exibida fica oculta como controladora. A função
   mount_content em motorLab/presentation.py transfere a barra de menus e o
   conteúdo central para a aba Motor. A origem dos popups é a janela do MotorLab.
3. motorLab/tabs/openmotor.py separa a rolagem dos campos e do gráfico, mantém
   as ações acessíveis e associa as instâncias de diálogo à janela principal.
   DialogPresenter restaura, reposiciona quando necessário e pede foco ao Qt.
4. motorLab/window.py centraliza Projeto, atalhos e encerramento. Grão e
   Foguete compartilham o JSON do MotorLab. Motor mantém um documento independente.
   Trocar de JSON não troca o documento da integração. Os avisos ao sair são separados.

O histórico da adaptação e as imagens da correção de coordenadas de 0.2.2
permanecem no [registro de estado](STATUS.md).

## Falhas reproduzidas e correções

| Caso | Base auditada | Correção e regressão |
|---|---|---|
| Referência relativa | Um arquivo válido na pasta do JSON aparecia como ausente ao iniciar em outro diretório. | load_project resolve a referência contra a pasta do JSON. Salvar como preserva o destino original como caminho absoluto. |
| Preferências | Trocar o passo para 25 e reabrir a janela retornava 10. | A janela normal lê e grava o estado do painel Projeto, grade, ajuste e passo em QSettings no formato INI do usuário. Um teste com INI temporário confirmou restauração e cancelamento. |
| Perfil dos testes | A inicialização usava os mesmos diretórios de preferências e logs da sessão pessoal. | Os modos de diagnóstico do app e a matriz de layout redirecionam os diretórios de dados e logs externos para perfis temporários, antes da importação externa. |
| Avisos de dependências | O pacote anterior incluía só parte dos metadados dos pacotes instalados. | build.ps1 copia os metadados disponíveis dos pacotes fixados, além da licença do openMotor. |
| Estabilidade do próprio teste | A primeira compilação parou no quinto ciclo. Uma única asserção testava exibição e foco depois de uma espera fixa. | O teste agora espera a ativação Qt, distingue a falta de visibilidade da falta de foco e registra o ciclo. A primeira falha não permite atribuir causa específica ao aplicativo. |

O esquema permanece v2, com leitura de v1. Nenhum arquivo é migrado por
simples abertura. A normalização de referências relativas passa a constar
no arquivo quando o usuário salva. Preferências são globais ao usuário e
não fazem parte de um projeto. Não são armazenados texto do projeto nem
caminhos de referências no arquivo INI de preferências da janela.

## Dependências e licenças

As 33 versões do ambiente coincidiram com requirements-build.txt. pip check
não detectou conflitos nos pacotes instalados. As oito importações verificadas
por tests/check_openmotor.py funcionaram. O checkout externo é carregado
diretamente e não aparece como distribuição instalada. Ao comparar seu
pyproject.toml com o ambiente, 15 de 17 requisitos foram satisfeitos. Faltam
pyqt-distutils e ruff, declarados a montante. O fluxo local chama pyuic6 pelo
Python e não executa o linter. Não foi validada a construção do pacote externo
como distribuição independente. O requirements.txt legado do openMotor fixa
PyQt6 6.7.1, enquanto o pyproject.toml admite versões a partir de 6.7.1.
A auditoria usou somente 6.12.0.

A tabela registra os metadados locais e inclui ferramentas de compilação.
A presença de metadados não prova que o código do pacote foi carregado.
O projeto externo declara GPL-3.0-only. Não foi encontrada licença própria
na raiz do MotorLab. A redistribuição pública do executável e os avisos das
bibliotecas nativas exigem revisão própria. Este inventário não certifica
conformidade jurídica nem atribui uma licença ao MotorLab.

| Distribuição | Versão | Licença ou declaração local |
|---|---|---|
| altgraph | 0.17.5 | MIT |
| contourpy | 1.4.0 | BSD-3-Clause |
| cycler | 0.12.1 | BSD |
| Cython | 3.3.1 | Apache-2.0 |
| docopt | 0.6.2 | MIT |
| ezdxf | 1.4.5 | MIT |
| fonttools | 4.68.0 | MIT |
| ImageIO | 2.38.1 | BSD-2-Clause |
| kiwisolver | 1.5.1 | Modified BSD |
| lazy-loader | 0.6 | BSD-3-Clause |
| matplotlib | 3.11.2 | Licença própria do Matplotlib |
| networkx | 3.7 | BSD-3-Clause |
| numpy | 2.5.4 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| packaging | 26.3 | Apache-2.0 OR BSD-2-Clause |
| pefile | 2024.8.26 | MIT |
| pillow | 13.0.0 | MIT-CMU |
| platformdirs | 4.14.5 | MIT |
| pyinstaller | 6.22.3 | GPLv2 ou posterior com exceção do empacotador |
| pyinstaller-hooks-contrib | 2026.11 | Classificadores Apache e GPLv2 |
| pyparsing | 3.3.3 | MIT |
| PyQt6 | 6.12.0 | GPL-3.0-only |
| PyQt6-Qt6 | 6.12.0 | LGPL v3 |
| PyQt6_sip | 13.13.0 | BSD-2-Clause |
| python-dateutil | 4.0.0 | BSD-3-Clause |
| pywin32-ctypes | 0.2.3 | BSD-3-Clause |
| PyYAML | 6.0.3 | MIT |
| scikit-fmm | 2025.6.23 | BSD e exceções por diretório |
| scikit-image | 0.26.0 | BSD-3-Clause e exceções por arquivo |
| scipy | 1.18.1 | BSD e avisos adicionais |
| setuptools | 84.2.1 | MIT |
| tifffile | 2026.11.8 | BSD-3-Clause |
| typing_extensions | 4.16.0 | PSF-2.0 |
| tzdata | 2026.6 | Apache-2.0 |

## Exceções e diagnóstico

Em uso normal, app.py instala report_error após a construção da aplicação.
Exceções Python não tratadas em slots geram mensagem e traceback em
`%TEMP%/MotorLab-erro-*.log`. Se a gravação falhar, a caixa informa o erro.
Nos testes de janelas, estabilidade e inicialização, o manipulador Qt e
sys.excepthook escrevem em `%TEMP%/MotorLab-Windows-*/diagnostico.log`.
Falhas anteriores à instalação do hook, erros capturados internamente por
terceiros e falhas nativas podem escapar dessa cobertura.

Permanece o aviso Qt de tentativa de atribuir um segundo layout a MotorEditor,
também registrado na análise anterior do original. A contagem de widgets
mede crescimento durante os ciclos e não exclui redundâncias já existentes
no início. O empacotamento sinalizou scipy.special._cdflib. Os testes de
interface não cobrem todos os caminhos de importação tardia. Os metadados
de Cython não fornecem um arquivo separado de licença nesta instalação.

## Protocolo

O QTest envia eventos aos controles. Os testes de arquivos usam pastas e INI
temporários e simulam respostas dos seletores e uma falha de substituição.
O painel sintético usa o mesmo DialogPresenter da aplicação. A medição de
popups cobre também controles da janela incorporada. A tolerância horizontal
é de 2 unidades lógicas no Qt e 3 pixels na medição nativa do Windows.

| Cenário | Esperado | Observado |
|---|---|---|
| Descoberta unittest | Executar inclusive os casos novos de arquivos | 19/19 passaram em duas execuções |
| Gravar, reabrir e trocar A/B | Separar referências com nomes iguais, manter origem ao salvar como | Caminhos absolutos e relativos resolvidos, listas e conteúdo distintos, originais intactos |
| Cancelar, abrir JSON inválido ou ausente e falhar ao substituir | Manter estado anterior e avisar nos erros | Três avisos, alterações pendentes preservadas e nenhum temporário de gravação restante |
| Preferências | Persistir após saída aceita e ignorar saída cancelada | Painel oculto, grade e ajuste desativados e passo 2,75 restaurados |
| Submenu Exibir → Amostras → Série B | Atualizar seleção, tabela e curva | Série sintética 2, 1, 6, 3 exibida |
| Estabilidade em Python | Reabrir sem duplicar o diálogo nem acumular popups | 30 trocas de aba, 30 diálogos e 30 listas. 529 widgets e 16 diálogos, pico de 225906688 bytes |
| Menus e listas no executável | Manter alinhamento nas seis configurações | 29 medições em componentes fictícios e incorporados. Máximos de 0 no eixo X do Qt, 1 pixel no Windows e intervalo vertical de 1 unidade |
| Diálogos no executável | Abrir, recuperar de minimização e trazer de fora da tela | 36 verificações de proprietário, centro no monitor e foco Qt e Win32. Preferências e Sobre também abriram com foco |
| Inicialização pelo destino do atalho | Criar janela com três abas, entrar no loop Qt e sair normalmente | 10/10 processos, saída zero, sem PID residual. Picos amostrados de 231632896 a 232755200 bytes |
| Executável instalado, --test-ui | Exercitar botões, atalhos, documentos, navegação e visualização | 8/8 passaram |
| Executável instalado, --test-stability | Repetir a sequência em Grão, Motor e Foguete | 3/3 casos de arquivos e preferências, 30/30 alternâncias, 30/30 diálogos e 30/30 listas |
| Atalho .lnk com --test-startup | Iniciar com perfil isolado e sair | Saída zero. Apenas a sessão anterior permaneceu aberta |

A instalação repetiu a sequência já aprovada em dist. Nas 30 amostras da
instalação, o conjunto de trabalho passou de 238862336 para 239390720 bytes,
com pico de 245837824 bytes. A contagem permaneceu em 529 widgets e 16
diálogos. Não houve exceção registrada nas execuções finais. Essa janela de
observação curta não exclui vazamentos lentos.

A matriz de janelas usou Projeto aberto, fechado e alargado, janela movida,
maximizada e restaurada no monitor principal a 150%. O Windows ajustou a
geometria solicitada da janela e de Preferências, com avisos setGeometry.
Os critérios de alinhamento e foco foram atendidos após esses ajustes.
Não se verificou cada campo dessas janelas em todos os tamanhos.

## Capturas do executável instalado

As seis capturas selecionadas mostram componentes de teste. Na inspeção
visual, a lista acompanhou o painel alargado e o diálogo permaneceu dentro
da janela sem o painel. Os quatro pontos correspondem à coluna de valores.
As mensagens aparecem sobre a área de teste.

| [Menu](interface-023/aberto-menu.png) | [Lista](interface-023/largo-lista.png) | [Diálogo](interface-023/fechado-dialogo.png) |
|---|---|---|
| ![Menu](interface-023/aberto-menu.png) | ![Lista](interface-023/largo-lista.png) | ![Diálogo](interface-023/fechado-dialogo.png) |
| ![Tabela e curva](interface-023/amostras.png) | ![Informação](interface-023/Mensagem.png) | ![Alerta](interface-023/Alerta.png) |

## Instalação e limites

O atalho MotorLab.lnk foi preservado. A instalação paralela evita encerrar
a sessão 0.2.2 com alterações pendentes. O destino agora é
`%LOCALAPPDATA%\Programs\MotorLab-Alternativo\MotorLab.exe`. O SHA-256 do
executável instalado coincide com o de dist/MotorLab/MotorLab.exe,
`EBA716EF8A125BE60C15812B31BA68B82002B47BDCEBA07CD632B1002964C757`.
A comparação de hash cobre o executável principal.

Não foram revalidados nesta rodada outros DPIs, múltiplos monitores,
o seletor nativo do Windows, a sessão pessoal, uso prolongado, todas as
ferramentas externas ou a correção de resultados e alertas de engenharia.
Não houve alterações nos modelos ou no checkout externo.
