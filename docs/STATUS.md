# MotorLab — Etapa 0 de estabilização

## Referência de 15/12/2026

A branch main local partiu do diagnóstico 44b99ee. A main remota indicava
bc51135. A integração preexistente foi registrada separadamente em ab6c9ba.
O repositório externo continua ignorado em external/openMotor, revisão
dcc7fd62045d55036451b833f60e16a786f4685d, versão exibida 0.6.2.

## Estado da aplicação

- app.py inicia a janela principal com três abas. O editor também inicia
  sem a pasta externa. O pacote Windows inclui a janela externa.
- Grão usa grain.py e canvas.py para editar círculos e polígonos independentes.
  geometry.py valida limites e vértices. As propriedades precisam ser aplicadas
  e o desenho concluído. Rascunhos continuam fora do arquivo.
- project.py lê v1 e v2 e grava JSON v2 por substituição atômica. Não houve
  alteração de esquema. O projeto contém nome, descrição, referências e formas.
- A segunda aba hospeda um documento independente. Resultados exibe caminhos.
  Não há sincronização de geometria, importação de resultados nem gráficos
  próprios do MotorLab.

## Correções verificadas

- Abrir o mesmo projeto e escolher Salvar recarrega os dados atualizados.
  Um JSON inválido preserva a janela. Inteiros extremos são rejeitados sem
  transbordar a conversão numérica.
- O fechamento confere se o salvamento externo realmente terminou antes de
  descartar a janela. Os atalhos compartilhados ficam com o MotorLab.
- Referências repetidas são filtradas na inclusão. Resultados identifica
  caminhos ausentes ao mostrar a aba e ao trocar o projeto ou as referências.
- O painel de propriedades permite rolagem. A janela respeita a área disponível.
  Concluir exige três pontos. Cancelar, excluir e remover referência dependem
  do estado da edição ou seleção. A lista fica bloqueada durante o desenho.
- O editor aceita dimensões de polígonos até a amplitude das coordenadas locais.
  A mensagem de erro de vértices orienta sobre o formato X;Y.

## Evidências

Windows 11 x64, Python 3.13.15, PyQt6 e Qt 6.12.0, PyInstaller 6.22.3.
Os comandos de teste e de compilação estão no [README](../README.md).

- Antes das alterações, 7/7 testes e 8/8 importações passaram. A aplicação
  local abriu e fechou com a janela externa.
- Após as alterações, 14/14 testes passaram na pasta de trabalho e em cópia
  temporária sem external, usando a mesma .venv. pip check sem conflitos.
  O script local de importações passou nos oito módulos.
- O modo --test-ui executou seis cenários na janela real iniciada pelo Python.
  Cobertura de menus Arquivo e Exibir, atalhos, avisos, referências, seleção,
  arraste, aplicação de propriedades, edição de vértices, grade, zoom, rolagem,
  enquadramento, abas e tamanhos 900 × 540, 1150 × 750 e 1366 × 720.
  A captura do editor em 900 × 540 foi inspecionada visualmente.
- As primeiras tentativas offscreen perderam foco após caixas modais.
  Os testes reativam a janela antes dos atalhos seguintes.
- Em teste adicional no Windows, o primeiro script de diálogo nativo
  manteve o nome padrão. O arquivo de teste foi conferido e removido.
  Com o campo correto e uma pasta temporária, dois processos Python distintos
  salvaram e reabriram ação.json pelos diálogos nativos. Nome, forma, estado
  e JSON coincidiram.

## Pacote Windows

- PyInstaller em modo onedir e windowed. Cabeçalho PE verificado como AMD64
  e subsistema Windows GUI. A compilação avisou sobre scipy.special._cdflib
  ausente. Nenhum cenário executado apresentou falha por esse aviso.
- 6/6 cenários passaram em dist e 6/6 na instalação permanente com --test-ui.
  O processo instalado partiu da pasta temporária com PATH restrito ao Windows,
  sem PYTHONHOME nem PYTHONPATH. Os testes incluem salvar, fechar a janela,
  mostrá-la de novo e abrir o JSON.
- O atalho MotorLab.lnk da Área de Trabalho abriu a janela responsiva
  Novo projeto — MotorLab em %LOCALAPPDATA%\Programs\MotorLab\MotorLab.exe.
  Python, Qt6Core e qwindows vieram de _internal. Fechamento verificado.
- SHA-256 do executável desta compilação
  `A0B73043BAB1F6F0DF63279C5C9C4C85A3803E3E6F47F86E22275728E021FEE2`.

## Limites

A suíte usa QTest e substitui os seletores de arquivos por caminhos temporários.
O fechamento com dois documentos alterados usa um gerenciador externo simulado.
O instalador foi executado para uma instalação inicial. A troca de versão
com backup ainda não foi exercitada.
Não foram exercitados os comandos internos de cálculo da aplicação externa,
todas as escalas de tela nem um segundo computador sem Python. A validação de
compatibilidade vale para a configuração testada. O pacote requer a pasta
_internal ao lado do executável. Não publicar arquivos de build no Git.
