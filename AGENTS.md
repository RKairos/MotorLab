# MotorLab — instruções de desenvolvimento

## Ambiente
- Windows, VS Code, Python 3.13 e PyQt6.
- Entrada do aplicativo: app.py.
- Pacote Python: motorLab. Preservar essa capitalização.
- Ambiente virtual: .venv.

## Forma de trabalho
- O Codex pode editar diretamente o código, executar testes, gerar builds e documentar resultados no escopo solicitado. Validar também o executável quando houver empacotamento.
- Trabalhar com um objetivo por etapa. Explicar o problema e a solução antes de editar.
- Conferir branch, status e diferenças. Preservar alterações locais e separar o trabalho do usuário do commit da etapa.
- Executar testes pertinentes com dados temporários isolados. Verificar a inicialização quando a interface mudar.
- Relatar arquivos alterados, comandos, ambiente, resultados, falhas e verificações pendentes. Nunca declarar aprovação sem execução.
- Se solicitada aplicação manual, indicar arquivo, classe ou função, trecho a localizar e substituição exata. Não entregar ZIP sem pedido.
- Aguardar retorno antes de iniciar outra funcionalidade.

## Organização
- Usar o código atual fornecido pelo usuário como referência.
- Se um arquivo necessário estiver desatualizado ou ausente, solicitá-lo.
- Preservar alterações existentes e evitar refatorações não relacionadas.
- Não adicionar dependências sem explicar sua necessidade.
- Separar interface, dados e validação.
- Ao alterar o JSON, explicar compatibilidade e migração.
- Manter README.md e docs/STATUS.md coerentes com a implementação.
- Não incluir .venv, __pycache__ ou arquivos pessoais nos pacotes de código.
