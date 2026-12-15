# MotorLab — Etapa 0 de retomada e diagnóstico

## Referência de 15/12/2026

A única branch local e remota encontrada foi main. O commit inicial 95b1a88
contém a aplicação. O commit bc51135, igual a origin/main na inspeção,
alterou apenas .gitignore. Esta etapa atualiza documentação e instruções.
Nenhum bloqueio exigiu mudar o código ou o formato dos projetos.

## Aplicação versionada

- app.py cria QApplication e MainWindow. A janela mantém o projeto, caminho
  e indicador de alterações. refresh distribui o projeto às três abas.
- Grão usa grain.py para ferramentas e propriedades e canvas.py para desenho,
  seleção, arraste, grade, ajuste, zoom e enquadramento. geometry.py valida
  círculos e polígonos independentes. Não há operações booleanas, rotação
  nem desfazer/refazer.
- project.py valida nome, descrição, arquivos e geometria em mm. Lê JSON v1
  com geometria vazia e salva v2 via arquivo temporário e substituição atômica.
  Novo, Abrir e Fechar consultam alterações confirmadas. Rascunhos ficam fora.
- openMotor mostra uma reserva de espaço. Resultados recebe nome e caminhos,
  sem importar conteúdo ou gerar gráficos.

## Diferenças locais preservadas fora do commit

app.py, motorLab/window.py e motorLab/tabs/openmotor.py foram modificados
antes da etapa. motorLab/openmotor_runtime.py e tests/check_openmotor.py
estavam sem rastreamento. Essa variante exige external/openMotor (ignorado,
HEAD dcc7fd6, versão informada 0.6.2) e bibliotecas além de PyQt6.
O arquivo requirements.txt não reproduz esse ambiente. A entrada local
exige o carregamento externo mesmo que MainWindow aceite uma janela ausente.

A segunda aba incorpora uma janela independente. Seu cabeçalho de projeto
fica oculto. Novo, Abrir e Salvar do MotorLab não sincronizam o documento
externo. O fechamento local consulta os dois estados de edição. Não há
transferência automática entre Grão, a janela incorporada e Resultados.

## Verificações executadas

Windows x64, Python 3.13.15 e PyQt6/Qt 6.12.0 na .venv existente.
Comandos a partir da raiz em PowerShell.

```powershell
.\.venv\Scripts\python.exe -B -m pip check
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
# Somente na variante local
.\.venv\Scripts\python.exe -B tests/check_openmotor.py
```

- pip check sem conflitos. O script local importou os oito módulos.
- 7/7 testes passaram na pasta local e 7/7 em extração temporária de
  bc51135 com o mesmo interpretador. A suíte usa offscreen por padrão e
  instancia MainWindow sem janela externa.
- Verificação adicional por script temporário com Qt windows e app.py via
  runpy em ambas as versões. A primeira tentativa errou ao verificar a aba
  inativa e o método QWidget.scroll. Após corrigir o script, passaram a
  abertura, alternância e visibilidade das três abas, exibição da janela
  incorporada local, atualização de Resultados, associação, gravação,
  novo projeto, reabertura, remoção da referência e fechamento sem pendências.
  O log externo informou migração de preferências e dados de 0.6.1 para 0.6.2.
- Sem inspeção visual manual, instalação limpa, diálogos nativos reais,
  simulação ou teste de fechamento com ambos os documentos modificados.
  O repositório externo ignorado não integra a suíte do MotorLab.

## Problemas e prioridade

1. Reproduzido localmente em MainWindow.open. Salvar, editar o nome, abrir
   o mesmo arquivo e escolher Salvar deixa o novo nome em disco e o antigo
   na janela com dirty falso. A leitura antecede may_discard. Outra gravação
   pode sobrescrever a edição. Salvar antes de abrir evita esse fluxo.
2. Ao mover o arquivo associado, Resultados continua exibindo o caminho
   antigo sem aviso. A lista aceita qualquer texto no JSON e a interface
   compara caminhos literalmente, com risco de duplicatas no Windows.
3. A variante local registra Ctrl+N, Ctrl+O e Ctrl+S duas vezes. A ambiguidade
   é um risco observado no cadastro das ações. O efeito das teclas está pendente.
4. geometry.number(10**400) gerou OverflowError. A abertura não captura
   essa exceção para coordenadas inteiras extremas.

Próxima etapa recomendada para o Codex após retorno do usuário: reproduzir
a reabertura em teste de regressão e corrigir apenas esse fluxo. Verificar
igualdade entre memória e disco após Salvar e preservar Cancelar e Descartar.
