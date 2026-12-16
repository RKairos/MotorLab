# MotorLab — editor geométrico 2D

O MotorLab 0.2.4 reúne o editor **Grão**, a aba **Motor** com o documento
independente e as referências de arquivos em **Foguete**. Os dois documentos são
salvos separadamente. Não há transferência automática de formas ou resultados.

## Categorias da aba Motor

O seletor no topo abre em **Sólido** a cada inicialização. Essa página
mantém a interface incorporada do openMotor. **Híbrido** e **Líquido**
mostram apenas um aviso de funcionalidade futura. Voltar a Sólido recupera
a mesma página e o mesmo documento. Trocar de aba mantém a seleção da sessão.
A categoria não altera o projeto nem é gravada no JSON.

## Usar a versão instalada

Abra **MotorLab** na Área de Trabalho. O instalador usa
`%LOCALAPPDATA%\Programs\MotorLab` ou, se os arquivos estão em uso e a
instalação paralela foi solicitada, `MotorLab-Alternativo` no mesmo diretório.
O destino do atalho identifica a instalação ativa. Mantenha a pasta
`_internal` junto do executável. O pacote Windows x64 inclui Python e Qt.

Confira a versão no canto inferior direito. Em **Grão**, os campos rolam
separadamente da lista e das ações. Ao aplicar uma posição fora da vista,
o editor volta a mostrar a forma. Em **Motor**, os campos e o gráfico têm
rolagem própria em telas menores. A barra de menus e o conteúdo são filhos
da aba. Os diálogos pertencem à janela principal. Um novo clique recupera
um diálogo minimizado ou fora do monitor. **Foguete** mantém as referências do projeto.

Ctrl+N, Ctrl+O, Ctrl+S, Ctrl+Shift+S e Ctrl+Q pertencem à janela principal.
Use os menus da segunda aba para o documento externo. Ao fechar, cada
documento com alterações confirmadas tem seu próprio aviso.

## Executar no Windows com PowerShell

Na raiz do repositório, crie o ambiente somente se ainda não existir.

```powershell
if (!(Test-Path .\.venv\Scripts\python.exe)) { py -3.13 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

No VS Code, selecione o interpretador da .venv. A configuração de F5 usa
app.py. Com apenas PyQt6 e sem a pasta externa, o editor funciona e a
aba Motor informa a indisponibilidade da integração. Para a versão
integrada, prepare o ambiente completo abaixo antes de iniciar.

## Gerar e instalar o pacote integrado

Use Python 3.13 x64. requirements-build.txt registra as versões usadas
para empacotar, inclusive PyInstaller e hooks. A pasta external é ignorada
no Git. Se ainda não existir, obtenha a revisão de referência.

```powershell
if (!(Test-Path .\external\openMotor)) {
    git clone https://github.com/reilleya/openMotor.git external/openMotor
    git -C external/openMotor checkout --detach dcc7fd62045d55036451b833f60e16a786f4685d
}
git -C external/openMotor rev-parse HEAD
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\build.ps1
```

O script gera módulos Qt ausentes a partir dos formulários externos e
recria `dist\MotorLab`. Reserve essa pasta para a saída da compilação.
Se a cópia externa já existir, confira a revisão e os módulos já gerados.

Feche o MotorLab. Teste o pacote antes de instalar.

```powershell
$processo = Start-Process .\dist\MotorLab\MotorLab.exe -ArgumentList '--test-ui' -PassThru -Wait
if ($processo.ExitCode -ne 0) { throw "Falha nos testes da interface" }
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\install.ps1
```

Quando houver trabalho pendente em uma versão aberta, use
`powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\install.ps1 -SideBySide`.
O instalador mantém o arquivo de atalho e troca seu destino para a pasta livre.
A sessão anterior continua na versão antiga até ser encerrada pelo usuário.
A instalação por usuário cria o atalho uma vez. Nas atualizações, o script
preserva a pasta anterior como `MotorLab-backup-*` em `%LOCALAPPDATA%\Programs`.
Guarde projetos fora da instalação. O pacote não tem assinatura digital.

## Começar a desenhar

- **+ Círculo:** cria um círculo de diâmetro 20 mm na origem. Selecione-o e altere
  X, Y e diâmetro à direita; clique em **Aplicar propriedades** para confirmar.
- **+ Polígono:** ativa o desenho por cliques nos vértices. Pressione Enter ou
  clique em Concluir polígono. O fechamento da última aresta é automático;
  não repita o primeiro ponto no final. Aceita polígonos convexos e côncavos.
- **Backspace:** remove o último ponto durante o desenho. **Esc** ou Cancelar
  desenho abandona os pontos ainda não concluídos.
- **Selecionar:** clique em uma forma ou em seu nome na lista à direita.
- **Mover forma:** arraste com o botão esquerdo ou edite X/Y e clique Aplicar.
- **Largura/altura:** redimensionam o polígono selecionado em torno da sua origem.
  Não há trava de proporção: as duas dimensões são independentes.
- **Editar vértices:** um par X;Y por linha, com ponto decimal, relativo à origem
  da forma. Exemplo: `10.5;-2`. Aplicar confirma; Cancelar mantém a forma anterior.
- **Excluir:** botão Excluir forma selecionada ou Delete com o foco no desenho.
- **Zoom:** roda do mouse. **Mover vista:** botão central pressionado e arraste.
- **Enquadrar:** mostra todas as formas; no desenho vazio, retorna à origem.
- **Grade:** pode ser ocultada. Ajustar à grade arredonda os pontos desenhados e
  as posições ao arrastar, usando o Passo. Os campos numéricos aceitam valores
  precisos independentemente do ajuste. Ao afastar o zoom, algumas linhas da
  grade são ocultadas para legibilidade; a legenda indica a grade visível.

Todos os valores são em mm, com X positivo à direita e Y positivo para cima.
Círculos usam seu centro como origem. Polígonos usam inicialmente o centro da
caixa delimitadora; os vértices são armazenados em relação a essa origem.
As formas são independentes. Sobrepor círculos/polígonos não cria furos, uniões
ou subtrações. Esta versão não tem desfazer/refazer nem rotação.

**Antes de salvar:** conclua o polígono e confirme os campos com Aplicar
propriedades. Pontos em andamento e campos ainda não aplicados são rascunhos
locais da interface e não fazem parte do projeto salvo.

## Projetos e arquivos

- O painel Projeto mantém nome, descrição e arquivos associados.
- Ctrl+S salva, Ctrl+O abre, Ctrl+N cria um projeto vazio.
- O asterisco indica alterações confirmadas ainda não salvas. Novo, Abrir e
  Fechar oferecem Salvar, Descartar e Cancelar quando há essas alterações.
- Grade, ajuste, passo e disposição do painel Projeto são preferências do
  usuário armazenadas por QSettings em INI, separadamente dos projetos.
  O fechamento cancelado não grava preferências.
- Ao abrir um JSON, referências relativas são interpretadas a partir da pasta
  dele. Elas são gravadas como caminhos absolutos no próximo salvamento.
  A estrutura v2 permanece compatível. Os arquivos associados não são copiados,
  interpretados nem apagados ao remover a referência. Atualize as referências
  se mover os arquivos ou trocar de computador. Foguete sinaliza referências
  indisponíveis ao abrir a aba ou atualizar a lista.
- Projetos MotorLab versão 1 são abertos automaticamente com geometria vazia.
  Ao salvar, passam à versão 2, que inclui geometry/units/shapes. A versão antiga
  do programa não abre arquivos versão 2; use Salvar como para manter um original.
- O código valida os dados antes de carregar/salvar, rejeita números não finitos,
  polígonos degenerados ou com cruzamentos entre arestas não adjacentes e grava
  via arquivo temporário e substituição atômica.
- Limites do editor: 500 formas, 200 vértices por polígono, coordenadas locais e
  origens entre -1.000.000 e +1.000.000 mm, diâmetro de 0,001 a 1.000.000 mm.
  Os campos da interface exibem três casas decimais.

## Código

| Arquivo | Função |
|---|---|
| app.py | Inicialização |
| motorLab/window.py | Janela, menus e projeto compartilhado |
| motorLab/project.py | JSON, validação e migração v1 → v2 |
| motorLab/geometry.py | Validação das formas planas |
| motorLab/tabs/grain.py | Ferramentas, lista e propriedades |
| motorLab/tabs/canvas.py | Desenho, grade, zoom e interação com mouse |
| motorLab/tabs/categories.py | Seletor e pilha de páginas da aba Motor |
| motorLab/tabs/openmotor.py | Integração visual da página Sólido |
| motorLab/presentation.py | Transferência de conteúdo e ativação de diálogos |
| tests/check_windows.py | Medição de menus e janelas no Windows |
| motorLab/openmotor_runtime.py | Inicialização externa no código e no pacote |
| tests/test_ui.py | Interações Qt no código e no executável |
| motorLab/tabs/results.py | Lista de referências |
| tests/test_editor.py | Verificações de interface e persistência |

## Verificações

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

A suíte usa Qt offscreen por padrão. Para testar a integração no ambiente
de desenvolvimento, execute também os comandos abaixo.

```powershell
.\.venv\Scripts\python.exe tests/check_openmotor.py
.\.venv\Scripts\python.exe app.py --test-ui
.\.venv\Scripts\python.exe -m tests.check_layout
```

O modo `--test-ui` abre e fecha janelas automaticamente, usa projetos
temporários e grava o relatório em `%TEMP%\MotorLab-*.log`. O código de
saída esperado é zero. A primeira linha do relatório aponta para a pasta
das capturas. No Windows, tests.check_layout mede as três abas em nove
combinações de escala Qt e tamanho de janela. Os arquivos ficam em
%TEMP% e não entram no Git. Erros não tratados nos slots da interface
normal geram um aviso com o caminho do log, quando disponível. Veja os resultados e limites no [STATUS](docs/STATUS.md).

### Verificar menus e diálogos no Windows

Feche as demais instâncias. O diagnóstico alterna as abas, move e maximiza
a janela, redimensiona o painel Projeto e recupera diálogos fora da tela.
Use uma sessão gráfica desbloqueada e evite interagir durante a execução.

```powershell
.\.venv\Scripts\python.exe app.py --test-windows
$link = Join-Path ([Environment]::GetFolderPath("DesktopDirectory")) "MotorLab.lnk"
$exe = (New-Object -ComObject WScript.Shell).CreateShortcut($link).TargetPath
$teste = Start-Process $exe -ArgumentList '--test-windows' -Wait -PassThru
$teste.ExitCode
```

O resultado esperado é zero e a última linha de `diagnostico.log` deve ser
`OK`. Cada execução cria uma pasta `%TEMP%\MotorLab-Windows-*` com medidas e
imagens. Sem a integração, apenas os controles fictícios são exercitados.
A variável `MOTORLAB_QA_SCREEN` seleciona o índice do monitor a partir de zero.
Veja [diagnóstico e capturas comparativas](docs/STATUS.md).

### Auditoria de estabilidade

No Windows, use o mesmo $exe da seção anterior. Os diagnósticos usam um
perfil de teste do openMotor. Evite trocar o foco enquanto as janelas são
exercitadas. Os registros ficam em %TEMP% e o código esperado é zero.

```powershell
Start-Process $exe -ArgumentList '--test-stability' -PassThru -Wait
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tests\check_startup.ps1
```

O primeiro comando verifica arquivos, preferências e 30 ciclos gráficos.
O segundo abre e fecha dez processos independentes e gera um CSV.
Consulte a [auditoria de integração](docs/VALIDATION_OPENMOTOR.md) para
verificar a cobertura, evidências e limites. Os dados são sintéticos.
