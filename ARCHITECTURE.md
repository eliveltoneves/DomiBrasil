# Arquitetura
## Estrutura de execução
A fundação entregue é estática e reproduzível sem serviços. O domínio da calculadora é uma função pura coberta por testes. A próxima fatia introduz um monólito modular Django com templates HTML, sessões e admin. O servidor passará a servir as páginas públicas preservando o HTML e o módulo de cálculo. PostgreSQL será o banco compartilhado. Uma aplicação e uma origem simplificam permissões, CSRF, indexação e publicação para uma equipe pequena.

Separar os módulos contas, editorial, catálogo e galeria dentro do mesmo projeto. Views validam entradas e chamam serviços de publicação em transação. Consultas públicas selecionam somente revisões aprovadas. Templates escapam conteúdo. Introduzir DRF quando houver consumidor externo, Next.js quando houver necessidade medida de renderização independente e Redis/Celery quando uma fila persistente justificar o custo. CSS próprio atende a primeira interface. Docker Compose entra junto com PostgreSQL. Usar armazenamento compatível com S3 na etapa de uploads.

## Modelo relacional proposto
Cada tabela abaixo tem chave primária id. Campos terminados em _id referenciam o registro correspondente. Datas de auditoria em UTC.

| Tabela | Campos e restrições centrais |
|---|---|
| Usuário, grupo, permissão | Modelos de autenticação Django. Grupos de membro, editor, revisor e moderador. Administração de permissões restrita. |
| Era, Patch | Nome e slug únicos para era. Identificador oficial único e data para patch. |
| Entidade | Slug único, tipo e nome pt-BR. Identidade estável entre patches. |
| Atributo | Código único, tipo e unidade canônica. |
| Fonte | URL, título, responsável, data de consulta, condição de uso e localizador do trecho. |
| Revisão | entidade_id, patch_id, era_id, nível, número, estado, autor_id, revisor_id. Chave única por entidade, patch, nível e número. |
| Valor | revisão_id, atributo_id, valor decimal ou textual com restrição de exclusividade. Um valor por atributo na revisão. |
| Evidência | valor_id, fonte_id, confiança, justificativa. Relação N:N admite fontes divergentes. |
| Artigo e versão de artigo | Slug único. Versão com artigo_id, era_id, corpo, autor_id, revisor_id, estado, data e fontes via tabela associativa. |
| Layout | autor_id, era_id, finalidade, descrição, chave privada do objeto, checksum, estado, moderador_id e motivo. |
| Evento de revisão | Ator, data, ação e FK para o objeto afetado. Registrar na mesma transação da decisão. |

Índices em estado/era/finalidade e entidade/patch/nível. Uma publicação corrente por entidade, patch e nível via índice único parcial. Correção cria nova revisão, arquiva a anterior e troca a corrente atomicamente. Preservar histórico e proteger referências contra exclusão em cascata acidental. Um dado ausente permanece desconhecido.

## Entrada de dados e confiança
Editor registra origem autorizada e versão em staging. Normalização resolve entidade, unidade e nível. Importação usa identificador de lote e hash do registro para repetir sem duplicar. Conflitos de unidade, patch ausente e fontes divergentes seguem para revisão. Alta confiança exige fonte primária aplicável ao patch e revisão independente. Média identifica observação reproduzida e contextualizada. Baixa identifica relato pendente, visível apenas à equipe. Testar fórmulas com exemplos documentados antes de habilitá-las. A calculadora entregue usa exclusivamente aritmética de duração.

## Operação e segurança
Membro altera seus rascunhos. Editor propõe alterações. Revisor aprova trabalho de outro autor. Moderador decide sobre layouts. Verificar permissão e propriedade no servidor em cada mutação. Sessões com cookies Secure, HttpOnly e SameSite, HTTPS, CSRF, limitação de tentativas e recuperação com token expirável. Desativar debug em produção e injetar segredos pelo ambiente.
Uploads em quarentena privada, limite de bytes e pixels, verificação por decodificação, regravação sem metadados e publicação somente após aprovação. Registrar autorização do autor e canal de retirada. Erros públicos com identificador de requisição, logs estruturados sem senha ou conteúdo privado. Monitorar latência, fila editorial e falhas. Exercitar restauração de banco e objetos antes do piloto.

### Incremento de contas
O módulo portal serve a página inicial com navegação de conta e usa autenticação de sessão Django. O banco de desenvolvimento é SQLite. A conexão PostgreSQL via variáveis de ambiente aceita um servidor gerenciado, incluindo Supabase como provedor de banco. A identidade dos jogadores pertence ao Django.

### Editorial implementado
O app editorial persiste cada guia com URL estável pelo ID, autoria, era textual, fonte, estado, revisor e data de publicação. A transição de estado usa atualização condicional no banco. Apenas guias publicados entram nas consultas públicas. A primeira versão permite editar rascunhos e mantém o artigo publicado imutável. A separação de artigo e revisões do modelo proposto será necessária para corrigir publicações preservando histórico.

### Catálogo implementado
A wiki usa Ficha com unicidade por slug, patch e nível, e Valor com unicidade por ficha e atributo. Cada valor armazena quantidade decimal, unidade, confiança e URLs das evidências. Uma transação carrega o lote histórico imutável, preservando registros existentes em reexecuções. O acesso público é somente de leitura. O registro de revisões editoriais para um mesmo patch fica para o próximo incremento.

### Revisões de valores
Correcao referencia um Valor e a versão editorial usada pelo autor. A versão zero é a carga original. A publicação grava data e revisor na mesma atualização condicional, com índice único parcial sobre valor e versão-base publicada. O valor vigente é a publicação de maior versão ou a carga original. O detalhe usa a mesma coleção de revisões para compor o valor vigente e o histórico. Propostas recusadas e pendentes ficam fora da consulta pública.

### Armazenamento da galeria no MVP local
O upload é decodificado, limitado a 5 MiB e 12 megapixels, redimensionado até 2048 pixels no maior lado e regravado em JPEG sem os metadados de origem. Layout guarda a imagem normalizada em campo binário privado, junto com a autorização de uso. Uma única inserção persiste mídia e metadados. As consultas de listagem excluem o campo binário. A rota de imagem verifica estado e permissão a cada leitura. A decisão de moderação grava estado, responsável, motivo e data em uma atualização condicional. O banco mantém os arquivos nesta etapa local; para a hospedagem com maior volume, a arquitetura prevê objetos privados em storage compatível com S3.
