# MotorLab 0.2.1 — revisão da interface em 15/12/2026

Base local e remota da revisão em main, dbef7c1. A versão é exibida no
canto inferior direito. As abas são Grão, Motor e Foguete.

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
- A aba Motor hospeda um documento independente. Foguete exibe caminhos.
  Não há sincronização de geometria, importação de resultados nem gráficos
  próprios do MotorLab.

## Correções verificadas

- Abrir o mesmo projeto e escolher Salvar recarrega os dados atualizados.
  Um JSON inválido preserva a janela. Inteiros extremos são rejeitados sem
  transbordar a conversão numérica.
- O fechamento confere se o salvamento externo realmente terminou antes de
  descartar a janela. Os atalhos compartilhados ficam com o MotorLab.
- Referências repetidas são filtradas na inclusão. Foguete identifica
  caminhos ausentes ao mostrar a aba e ao trocar o projeto ou as referências.
- O painel de propriedades permite rolagem. A janela respeita a área disponível.
  Concluir exige três pontos. Cancelar, excluir e remover referência dependem
  do estado da edição ou seleção. A lista fica bloqueada durante o desenho.
- O editor aceita dimensões de polígonos até a amplitude das coordenadas locais.
  A mensagem de erro de vértices orienta sobre o formato X;Y.

## Diagnóstico visual e correções da versão 0.2.1

- Na abertura, a área de Motor tinha 1098 × 776 unidades lógicas para
  uma janela de no mínimo 1300 × 850. A última linha começava em Y 817.
  A captura do executável antigo confirmou o corte mesmo quando a API de
  acessibilidade indicava visibilidade. A janela agora ocupa o layout da aba.
  O editor e o gráfico têm rolagens separadas. As ações permanecem fora delas.
- O painel de campos de Grão deslocava os botões além do limite visível
  quando a altura diminuía. A lista agora usa menos espaço e os botões ficam
  fixos. Os campos de dimensões deixaram de ocultar métodos de QWidget.
- A forma podia sair da vista ao aplicar X/Y. A seleção pela lista e a edição
  reposicionam a vista quando necessário. Aplicar sem alterações dá retorno.
- Três aberturas do editor de vértices deixavam três diálogos filhos na memória.
  Diálogos temporários são liberados ao concluir. Os reutilizáveis da integração
  receberam uma janela proprietária. Exceções Python não tratadas nos slots
  geram aviso e tentativa de registro. No modo de teste, falham a execução.

## Evidências desta revisão

Windows 11 x64, Python 3.13.15, PyQt6 6.12.0 e PyInstaller 6.22.3.
Comandos reproduzíveis no [README](../README.md).

| Execução | Evidência |
|---|---|
| unittest discover | 16/16, incluindo a variante sem janela incorporada |
| app.py --test-ui | 8/8 com as três abas |
| MotorLab.exe --test-ui em dist | 8/8 |
| MotorLab.exe --test-ui instalado | 8/8 |
| tests.check_layout | 9/9 combinações e 27 capturas das abas |
| Atalho existente | Mesmo SHA-256 do atalho, abertura e alternância verificadas |

A matriz usou a plataforma windows do Qt. Em cada processo, o fator de escala
foi ajustado para obter 100%, 125% e 150% efetivos em janelas equivalentes a
1366 × 768, 1920 × 1080 e 2560 × 1440 pixels, com arredondamento lógico.
O monitor permaneceu a 150%. O primeiro ensaio offscreen usava uma fonte
substituta e não representava o layout do Windows. Na comparação entre Python
e instalação, 28/28 imagens tiveram as mesmas dimensões e 23/28 foram idênticas.
As diferenças se concentraram no gráfico, caminhos temporários e marcas dos
controles. Os testes verificam estados, coordenadas, destino do clique,
alterações nos dados, alternância, repetição e descarte de diálogos.

O instalador gerou backup antes da troca. O SHA-256 de MotorLab.exe instalado
coincide com o de dist, `848390E03DCED899C53473D2927CFC75779BD91C36C3A518571AC04BCB36FB80`.

## Limites

- As escalas adicionais são emuladas pelo Qt. Janelas estreitas podem exigir
  rolagem nos campos e no gráfico. Não houve alteração de resolução do monitor.
- A suíte injeta caminhos temporários nos seletores de arquivos. O teste
  simultâneo de dois documentos pendentes usa um gerenciador simulado.
- A cobertura de Motor inclui os controles principais da lista, abrir e fechar
  o editor e mostrar o diálogo auxiliar. Não cobre todos os comandos internos
  da biblioteca externa, cálculos ou validação de resultados de engenharia.
- O empacotador avisou sobre scipy.special._cdflib ausente. Nenhum cenário de
  interface executado apresentou falha relacionada. O pacote requer _internal.
