# DomiBrasil
Conhecimento. Estratégia. Conquista.

Fundação local de um portal independente e não oficial para jogadores brasileiros de DomiNations. Este incremento entrega uma página inicial responsiva, um guia de planejamento e uma calculadora de conclusão de construção. O jogador fornece o tempo restante exibido no jogo.

## Executar
Na raiz do projeto, com Python 3 instalado, execute `python -m http.server 8000 --bind 127.0.0.1 --directory web`. Abra http://127.0.0.1:8000. Os módulos do navegador precisam de HTTP.
Para testar a aritmética e os limites, execute `node --test` com Node.js 20 ou posterior.

## Documentação
- [Requisitos e análise das oito referências](PRD.md)
- [Arquitetura, modelo de dados e segurança](ARCHITECTURE.md)
- [Etapas e critérios de aceitação](ROADMAP.md)
- [Instruções de contribuição](AGENTS.md)

A edição estática funciona sem cadastro e sem banco. O portal Django acrescenta contas e administração. A wiki e a galeria fazem parte do lançamento planejado.

## Portal Django
Para desenvolvimento local no PowerShell, execute na raiz do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:DOMI_DEV = '1'
$env:DJANGO_SECRET_KEY = (.\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))")
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py test
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver
```

A página inicial em http://127.0.0.1:8000 leva ao login e ao cadastro. Administração em /admin/. SQLite serve ao desenvolvimento. Para PostgreSQL configure PGHOST, PGDATABASE, PGUSER, PGPASSWORD e PGPORT no ambiente do servidor antes de migrar. Use banco e esquema privados da aplicação. A implantação remota depende da configuração do ambiente, arquivos estáticos e HTTPS.


## Recuperação de senha e papéis
O cadastro solicita um e-mail. O link “Esqueci minha senha” na tela de entrada envia um link de uso único, válido por uma hora. Em desenvolvimento (DOMI_DEV=1), a mensagem aparece no console local. Em produção configure SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD e DOMI_FROM_EMAIL para um serviço SMTP com STARTTLS. Use um domínio HTTPS permitido em DOMI_HOSTS e configure a aplicação para reconhecer o protocolo externo. Para contas anteriores sem e-mail, um administrador deve confirmar a identidade do titular por um canal conhecido e cadastrar o endereço no admin.

A migração cria os grupos Editor, Revisor e Moderador. Um superusuário pode atribuí-los em /admin/auth/user/. O editor recebe portal.propor_conteudo, o revisor portal.revisar_conteudo e o moderador portal.moderar_layout. Os grupos não concedem acesso administrativo. Os módulos futuros devem validar essas permissões no servidor e impedir revisão do próprio conteúdo.

## Blog estratégico
Execute as migrações antes de abrir /blog/. O administrador atribui o grupo Editor a um autor e Revisor a outra pessoa. Na lista do blog, o editor acessa “Meus rascunhos”, escreve o guia com era e referência e envia para revisão. Em “Revisar guias”, o revisor pode devolver o texto ou publicá-lo. O guia publicado ganha uma página permanente e o mais recente aparece na página inicial. A edição estática continua disponível apenas como demonstração da calculadora.

## Wiki
A página inicial do portal dá acesso a /wiki/. Ao executar manage.py migrate, o Django carrega duas fichas históricas da Era da Automação no patch 12.0. Para repetir a carga, execute python manage.py carregar_wiki. O lote registra pontos de vida, unidade e duas referências comunitárias por ficha. O jogador pode combinar filtros de tipo, era e patch e compartilhar o endereço do nível específico.

## Correções de valores da wiki
Após migrate, um editor pode abrir uma ficha e escolher “Propor correção” no atributo. Ele informa a quantidade na unidade indicada, uma URL de evidência e a justificativa. Outra pessoa com o papel Revisor decide em /wiki/revisar/. A publicação atualiza a ficha pública e disponibiliza o histórico no mesmo endereço. Uma proposta baseada em valor superado precisa ser recusada e reapresentada sobre a versão vigente.

## Galeria de layouts
Atualize as dependências com python -m pip install -r requirements.txt e execute python manage.py migrate. Acesse /layouts/ pela página inicial. Um membro envia PNG ou JPEG próprio ou autorizado, com título, era, objetivo e descrição acessível. A área Meus envios mostra a decisão e o motivo de devolução. O grupo Moderador pode aprovar ou devolver imagens enviadas por outras pessoas. A galeria pública aceita filtros combinados por era e objetivo.

## Guias, fichas e calculadora
Execute python manage.py migrate para habilitar o campo opcional de ficha no formulário editorial. O editor pode associar o guia a um nível específico de um patch. O revisor confere o vínculo antes de publicar. Guias existentes sem associação oferecem acesso ao catálogo. O leitor pode abrir a calculadora a partir do guia ou da ficha e preencher a duração observada no jogo.

## Validação do piloto
O workflow .github/workflows/piloto.yml instala o portal, verifica migrações, roda os testes Django contra PostgreSQL 17 e os testes Node, cria um dump e o restaura em outro banco vazio. Compara os dados da aplicação e verifica as migrações do destino. Para ativá-lo, o conteúdo desta pasta deve estar na raiz do repositório GitHub com Actions habilitado.

Para subir apenas o banco de desenvolvimento, defina DOMI_DB_PASSWORD no ambiente e execute docker compose up -d --wait db. Configure o Django com PGHOST=127.0.0.1, PGPORT=5432, PGUSER=domibrasil, PGDATABASE=domibrasil e PGPASSWORD igual à senha do Compose. Use PGSSLMODE=disable somente nessa conexão local. Execute as migrações e inicie o Django como descrito acima. O endpoint /saude/ retorna 200 quando o banco responde ou 503 quando a consulta falha.

## Homologação na Vercel
Importe este repositório como projeto de homologação Django. A entrada é portal/wsgi.py. Configure DJANGO_SECRET_KEY, PGHOST, PGPORT, PGUSER, PGPASSWORD e PGDATABASE no ambiente de homologação. Use uma conexão PostgreSQL dedicada à homologação, preferencialmente via pooler de sessão do Supabase, com TLS. Restrinja o acesso da Data API às tabelas privadas do Django. Mantenha DOMI_DEV desativado. Para um alias estável, adicione seu hostname exato a DOMI_HOSTS. Configure o SMTP para testar a recuperação de senha.

Aplique as migrações uma vez a partir de uma sessão autorizada apontando para esse banco, antes de liberar o acesso. A rota /saude/ verifica a conexão. Confirme também a carga em /wiki/, o CSS em /static/style.css e uma sessão autenticada via HTTPS. Evite apontar previews de branches para o banco de produção.

## Comparar fichas
Na wiki, abra “Comparar fichas”, escolha duas entradas e clique em “Comparar”. O endereço do resultado pode ser compartilhado. Cada linha combina atributo e unidade e usa a fonte da última correção publicada ou da carga original. Ausências aparecem como “Sem dado”.
