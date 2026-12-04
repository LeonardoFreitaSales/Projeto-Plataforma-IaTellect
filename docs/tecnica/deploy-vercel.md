# Deploy do IaTellect

Abra [a plataforma](https://iatellect.vercel.app/) e selecione **Entrar**. O site usa uma função Python da Vercel e um banco Turso próprio. O notebook pode ficar desligado.

## Onde cada parte roda

| Recurso | Local |
|---|---|
| Código, revisão e testes | GitHub, repositório Projeto-Plataforma-IaTellect |
| Produção | Vercel, equipe lfsa, projeto iatellect, plano Hobby |
| Banco de produção | Turso, recurso iatellect, plano Starter selecionado a US$ 0/mês |
| Entrada HTTP | api/index.py, com as rotas definidas em vercel.json |
| Configuração privada | Vercel → iatellect → Settings → Environment Variables → Production |

O backend lê TURSO_DATABASE_URL e TURSO_AUTH_TOKEN fornecidos pela integração. ADMIN_PASSWORD serve para criar o primeiro administrador de um banco vazio. Mudar essa variável depois não troca a senha de uma conta existente. A integração Groq está desligada nesta configuração. Use credenciais diferentes para desenvolvimento e produção. Preserve os limites gratuitos; qualquer alteração de plano ou excedentes exige uma decisão do responsável.

## Vincular o repositório

Em Vercel → iatellect → Settings → Git, confira o repositório LeonardoFreitaSales/Projeto-Plataforma-IaTellect. Se o GitHub pedir autorização, conceda ao aplicativo Vercel acesso a esse repositório. Em Settings → Environments → Production, confira que a branch acompanhada é main. A raiz do projeto é a raiz do repositório.

## Publicar uma mudança

1. Crie uma branch a partir da main atualizada, altere o código e registre a mudança em CHANGELOG.md.
2. Faça commit, publique a branch e abra um pull request para main.
3. Confira os testes do GitHub e a prévia da Vercel, quando disponível. As credenciais do banco real estão configuradas em Production. Para testar autenticação em Preview, use um banco de teste separado.
4. Com o vínculo Git ativo, o merge na main aciona o deploy. Em Vercel → iatellect → Deployments, confira o ambiente Production, o hash do commit e o status Ready.
5. Abra a página inicial e /acesso.html. A rota /api/public/turmas deve responder HTTP 200 com uma lista JSON, que pode estar vazia. Faça login, confirme o painel e encerre a sessão.

## Se algo falhar

- Sem deploy após o merge: confira o vínculo Git, a permissão do aplicativo GitHub, a branch de produção e o acesso do autor do commit ao projeto.
- Página abre, mas login ou turmas falham: consulte os Runtime Logs da função e confira a conexão do recurso Turso com Production. Após corrigir uma variável, faça Redeploy para aplicá-la.
- Para recuperar uma versão do código, abra Deployments e selecione um deploy de produção conhecido como funcional. Confira o commit antes de promovê-lo ou usar o rollback disponível. Esse procedimento não restaura o banco.
- Para executar localmente, use python backend/server.py na raiz. O banco SQLite do notebook é independente do Turso de produção.

Nunca inclua tokens, senhas, arquivos .env, bancos locais ou backups em commits, prints ou chamados de suporte.