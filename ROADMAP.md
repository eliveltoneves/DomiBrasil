# Entregas incrementais
Cada linha é uma tarefa verificável. As etapas indicam dependência e ordem de entrega, sem pressupor tamanho da equipe.

| Etapa | Tarefa | Aceite |
|---|---|---|
| 0 · entregue | Registrar pesquisa, requisitos e decisões | Cinco documentos presentes, referência não confirmada identificada e hipóteses separadas dos dados do jogo. |
| 0 · entregue | Abrir a página inicial e calcular término | Formulário informa fuso, atravessa meia-noite, rejeita duração inválida e roda sem conta ou serviço externo. |
| 1 · próximo | Inicializar Django, PostgreSQL e Compose | Banco vazio recebe migrações, página inicial mantém URL e teste de saúde detecta indisponibilidade. |
| 1 | Implementar cadastro e sessões | Cadastro duplicado é tratado, sair invalida sessão e link de recuperação usado deixa de funcionar. |
| 1 | Configurar grupos e admin | Visitante e membro recebem acesso negado ao admin. Editor não promove seu próprio papel. |
| 2 | Entregar blog e navegação da home | Guia publicado aparece na lista e no filtro da era, rascunho não abre por URL direta. |
| 2 | Criar fichas da wiki e carga revisada | Uma tropa e uma construção têm fonte, patch e unidade por valor. Reimportar o lote mantém contagens. |
| 2 | Publicar correção com histórico | Leitura concorrente enxerga revisão completa. Versão anterior continua consultável e alteração identifica revisor. |
| 3 | Receber e moderar layouts | Arquivo inválido é recusado, rascunho é privado, aprovação libera imagem, filtro por era e objetivo encontra o item. |
| 3 | Integrar as jornadas | Guia liga à ficha e à calculadora. Home leva à galeria. Cada destino funciona em celular e por teclado. |
| 4 | Validar piloto | Executar testes em CI, conferir metas do PRD, restaurar backup em ambiente isolado e corrigir falhas de permissão antes de abrir cadastro. |
| Pós-piloto | Selecionar próxima ferramenta | Priorizar por demanda medida e disponibilidade de exemplos validados. Registrar decisão e dependências antes de implementar. |

### Avanço da etapa 1
Cadastro, login, logout, área de membro e admin Django implementados. A configuração aceita PostgreSQL e usa SQLite no desenvolvimento. Recuperação de acesso, grupos editoriais, Compose e verificação com PostgreSQL seguem pendentes.

### Entrega de recuperação e papéis
Fluxo de recuperação por e-mail e grupos editoriais disponíveis. Cobertura automatizada verifica solicitação para endereço desconhecido, troca de senha, invalidação do link, permissões exclusivas dos grupos e restrição ao admin. A entrega real de e-mail depende da configuração SMTP da implantação. O próximo incremento editorial deve aplicar as permissões nas operações sobre artigos e layouts.

### Entrega do blog
Blog, filtro por era, detalhe público, destaque na home e fluxo de rascunho, devolução e publicação independente implementados. Cada publicação tem autor, data e referência. Correções versionadas de artigos publicados e cadastro compartilhado de eras permanecem para a evolução do catálogo.

### Entrega da wiki básica
Concluída a tarefa de criar fichas e carga revisada. A migração instala uma construção e uma tropa com dados históricos do patch 12.0. Os testes cobrem carga repetida, navegação, filtros e consulta de nível inexistente. A próxima tarefa do catálogo é publicar correções mantendo o histórico editorial dentro do mesmo patch.

### Entrega do histórico da wiki
Correções de quantidade por atributo preservam patch, nível e unidade. A ficha mostra o valor publicado, a carga original e a sequência de publicações com autoria, aprovação, data, motivo e evidência. A próxima entrega funcional é receber e moderar imagens de layouts.

### Entrega da galeria
Envio autenticado, validação e normalização da imagem, consulta privada antes da aprovação, devolução com motivo, aprovação por moderador distinto e filtros públicos por era e objetivo implementados. A próxima tarefa é integrar as jornadas entre guia, ficha e calculadora e validar a navegação por celular e teclado.

### Integração das jornadas
Guia, ficha e calculadora conectados. O percurso início → blog → guia → ficha → calculadora e o acesso à galeria foram exercitados no Chromium por teclado com larguras de 320 e 390 px, sem rolagem horizontal nas páginas testadas. O teste utilizou guia sintético em banco temporário. Validação em aparelho físico e com leitores de tela permanece para o piloto.

### Evidências do piloto local
- Contas, permissões de revisão, moderação e acesso às imagens: suíte Django passou no SQLite. A prontidão do banco foi verificada em sucesso e falha simulada.
- Backup: banco SQLite temporário migrado com usuário e mídia binária sintéticos. A restauração em arquivo separado e a comparação do conteúdo levaram 0,059 s para 208.896 bytes. Integridade física, chaves estrangeiras e igualdade do dump lógico verificadas. O ensaio mede somente essa amostra.
- Acessibilidade: percurso por teclado em 320 e 390 px validado na etapa anterior. Contraste calculado para texto principal sobre o fundo claro e escuro: 14,74:1 e 15,84:1. Texto de destaque sobre painel: 5,89:1 e 8,04:1.
- Integração contínua: workflow PostgreSQL 17 preparado. A execução hospedada exige repositório GitHub de destino. O serviço de banco no Compose requer Docker.
- Metas que dependem do piloto hospedado: LCP móvel p75 até 2,5 s, menos de 1% de respostas 5xx, restauração representativa em até 4 h e quatro participantes entre cinco concluindo a jornada sem ajuda. Registrar contagens agregadas por etapa e medir na instância de homologação.
