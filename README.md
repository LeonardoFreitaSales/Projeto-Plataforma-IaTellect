<p align="center">
  <img src="docs/identidade-visual/assets/readme/banner.png" alt="Banner do IaTellect com a identidade visual da plataforma e uma prévia do painel acadêmico" width="1200">
</p>

<p align="center">
  <picture>
    <source srcset="docs/identidade-visual/assets/readme/logo.svg" type="image/svg+xml">
    <img src="docs/identidade-visual/assets/readme/logo.png" alt="Ícone da marca IaTellect" width="72">
  </picture>
</p>

# IaTellect

## Políticas acadêmicas de uso de IA

**Uso de IA com regras claras e responsabilidade.**

<p align="center">
  <img src="https://img.shields.io/badge/status-experimental-d98218?style=for-the-badge" alt="Status: experimental">
  <img src="https://img.shields.io/badge/Python-3-08758a?style=for-the-badge&amp;logo=python&amp;logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/SQLite-local-46bdc9?style=for-the-badge&amp;logo=sqlite&amp;logoColor=10243b" alt="SQLite local">
</p>

Protótipo de uma plataforma para organizar e consultar políticas acadêmicas sobre o uso de inteligência artificial (IA) em atividades de disciplinas. O sistema permite registrar regras por atividade e apoiar a comunicação entre administração, docentes e estudantes.

> [!WARNING]
> **Status:** projeto experimental/em desenvolvimento. Não foi comprovada publicação institucional. Não utilize com dados reais de estudantes nem disponibilize publicamente como serviço sem revisar autenticação, privacidade, segurança, hospedagem e backups.

> [!NOTE]
> Este é um protótipo demonstrativo. Seus resultados ainda precisam ser avaliados em testes com usuários.

## Navegação rápida

- [O que o sistema faz](#o-que-o-sistema-faz)
- [Fluxo em três passos](#fluxo-de-consulta-em-três-passos)
- [Estados de política](#estados-de-política)
- [Versão recomendada](#versão-recomendada-para-experimentar)
- [Como executar](#como-executar-localmente)
- [Perfis de acesso](#perfis-de-acesso)
- [Galeria de telas](#galeria-de-telas)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Testes](#testes)
- [Dados, privacidade e publicação](#dados-e-publicação-no-github)
- [Acessibilidade](#acessibilidade)
- [Próximos passos](#próximos-passos-recomendados)
- [Licença](#licença)
- [Guia de identidade visual](docs/identidade-visual/guia-identidade-visual.md)

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## O que o sistema faz

- Registra disciplinas e políticas com um dos seguintes estados: **permitido**, **permitido com restrições** ou **proibido**.

- Permite informar atividade, condições e detalhes da política.

- Organiza turmas, disciplinas vinculadas e solicitações de matrícula, que podem ficar pendentes, ser aprovadas ou recusadas.

- Apresenta ao estudante as disciplinas associadas às matrículas aprovadas e permite consultar as políticas cadastradas.

- A Lia consulta matérias, turmas e políticas visíveis ao perfil. Pergunte “Qual é a minha turma?” ou “Localize a matéria História”. Ao encontrar uma única matéria, a Lia passa a usá-la como contexto para perguntas como “E na prova final?”. O chat também oferece perguntas sugeridas e atalhos para as telas da plataforma.

- A reformulação com a Groq é opcional. No Windows, abra o Gerenciador de Credenciais, selecione **Credenciais do Windows → Adicionar uma credencial genérica** e cadastre o endereço `IaTellect/Groq`, o usuário `Groq` e a chave no campo **Senha**. Na mesma conta do Windows, execute `$env:LIA_GROQ_ENABLED='1'` no PowerShell e inicie ou reinicie o servidor a partir desse terminal. A integração fica desligada em modo de teste ou quando a credencial está ausente. Em outros sistemas, injete `GROQ_API_KEY` com o gerenciador de segredos do servidor e habilite `LIA_GROQ_ENABLED=1`. Quando uma consulta de política elegível fica sem resultado, a pessoa pode enviar aquela pergunta à Groq, revisar os termos sugeridos e pesquisar novamente.

- Oferece gestão de comunicados e histórico de operações.

- Possui controles de acesso por perfil e por disciplina no servidor, além de testes automatizados de permissões.

### Fluxo de consulta em três passos

| 1. Selecionar disciplina | 2. Consultar regras | 3. Verificar o nível |
| :---: | :---: | :---: |
| Escolha a disciplina e o tipo de atividade acadêmica. | Consulte as políticas, condições e detalhes cadastrados. | Confirme se o uso de IA está permitido, permitido com restrições ou proibido. |

### Estados de política

| Estado | Identificação visual | Significado |
| --- | :---: | --- |
| **Permitido** | ![Estado permitido em verde](https://img.shields.io/badge/Permitido-3e9c6a?style=flat-square) | Atividade em que o uso de IA é aceito. |
| **Permitido com restrições** | ![Estado permitido com restrições em amarelo](https://img.shields.io/badge/Com_restri%C3%A7%C3%B5es-e0a13e?style=flat-square) | Uso aceito com condições e detalhes registrados. |
| **Proibido** | ![Estado proibido em vermelho](https://img.shields.io/badge/Proibido-ce5365?style=flat-square) | Atividade em que o uso de IA não é permitido. |

> [!IMPORTANT]
> As cores ajudam a reconhecer os estados, mas não substituem seus rótulos. Verde, amarelo e vermelho não devem ser usados como decoração.

<p align="center">
  <img src="docs/identidade-visual/assets/readme/policy-states.png" alt="Representação dos três estados de política: permitido, permitido com restrições e proibido" width="1200">
</p>

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## Versão recomendada para experimentar

- **Executar a plataforma:** a [plataforma](backend/) usa Python e SQLite local para login, turmas e políticas.
A v4 serve o próprio [HTML do protótipo UX](frontend/index.html). Inicie o servidor para entrar, solicitar matrícula e consultar os dados do SQLite.

O [changelog](CHANGELOG.md) registra o histórico do projeto. Para recuperar o acesso administrativo local, execute `python backend/server.py --reset-admin` a partir da raiz.

## Requisitos

- Windows para usar o arquivo de inicialização incluído (`iniciar.bat`).

- Python 3 instalado e disponível no `PATH`.

- Navegador web atualizado.

O servidor usa módulos da biblioteca padrão do Python, incluindo `sqlite3`; não é necessário instalar um servidor de banco de dados separado.

## Acesso online

[Abra a plataforma](https://iatellect.vercel.app/) ou consulte o [guia de deploy](docs/tecnica/deploy-vercel.md).

## Como executar localmente

[Guia para abrir a main e o piloto de testes no Windows (TXT)](docs/tecnica/como-acessar-piloto-e-main.txt)

Para experimentar em um computador novo, instale Git e Python 3.12 e abra o PowerShell na pasta onde deseja guardar o projeto. Para testar o PR #26 enquanto está em revisão:

```powershell
git clone --branch fix/credencial-groq-windows https://github.com/LeonardoFreitaSales/Projeto-Plataforma-IaTellect.git
cd Projeto-Plataforma-IaTellect
```

Após o merge, use o mesmo comando de clone sem a opção `--branch fix/credencial-groq-windows`. Cada colega terá sua própria instalação SQLite. Para a demonstração, use dados fictícios. O acesso local funciona sem chave da Groq. Na primeira execução, entre com o usuário `admin` e a senha que você escolher no terminal. Mantenha o terminal aberto enquanto usa o navegador.

No Windows, a partir da raiz do repositório:

```powershell
cd backend
.\iniciar.bat
```

Abra [a apresentação do IaTellect](http://127.0.0.1:3002/) e clique em **Entrar**, ou vá direto para [a tela de acesso](http://127.0.0.1:3002/acesso.html). Também é possível iniciar com `python server.py` dentro de `backend/`.

Na primeira execução, defina a senha do administrador no terminal (entrada oculta e confirmação). Para automação, injete `ADMIN_PASSWORD` por um gerenciador de segredos. Instalações protegidas com SQLCipher usam o procedimento em [Backup e recuperação](docs/tecnica/backup-e-recuperacao.md).

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## Perfis de acesso

- **Administrador:** administra comunicados e usuários docentes e associa responsáveis às disciplinas.

- **Professor:** gerencia as disciplinas sob sua responsabilidade e as turmas permitidas; pode tratar matrículas e consultar as informações autorizadas para seu perfil.

- **Aluno:** solicita matrícula em uma turma. Depois da aprovação, pode consultar as disciplinas correspondentes e suas políticas.

<p align="center">
  <img src="docs/identidade-visual/assets/readme/profiles.png" alt="Descrição visual dos perfis de acesso administrador, professor e aluno" width="1200">
</p>

### Login de estudante

Na v4, o aluno entra com nome completo e senha. A aprovação da matrícula libera as disciplinas da turma. Para contas antigas sem senha, o administrador pode usar **Definir senha**.

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## Galeria de telas

As imagens registram o desenho original da [interface](frontend/) com dados de demonstração.

> [!NOTE]
> As capturas de tela apresentam dados fictícios de demonstração.

| Acesso à plataforma | Visão geral administrativa |
| :---: | :---: |
| <img src="docs/identidade-visual/assets/readme/screen-login.png" alt="Tela de login do IaTellect com acesso por perfil" width="600"> | <img src="docs/identidade-visual/assets/readme/screen-dashboard.png" alt="Painel administrativo do IaTellect com indicadores e pontos de atenção" width="600"> |
| **Login e seleção do perfil de demonstração.** | **Indicadores acadêmicos e ações prioritárias.** |

| Disciplinas e políticas | Clareza das políticas |
| :---: | :---: |
| <img src="docs/identidade-visual/assets/readme/screen-disciplinas.png" alt="Tela de disciplinas e políticas com filtros e cartões de disciplinas" width="600"> | <img src="docs/identidade-visual/assets/readme/screen-clareza.png" alt="Tela de clareza das políticas com índice e pontos de atenção" width="600"> |
| **Consulta das regras por disciplina e atividade.** | **Acompanhamento de cobertura e detalhamento.** |

| Área do estudante | Plano de uso responsável |
| :---: | :---: |
| <img src="docs/identidade-visual/assets/readme/screen-aluno.png" alt="Área do estudante com matrícula, disciplinas e políticas disponíveis" width="600"> | <img src="docs/identidade-visual/assets/readme/screen-uso-responsavel.png" alt="Plano de uso responsável com checklist e rascunho de declaração" width="600"> |
| **Disciplinas liberadas para a matrícula aprovada.** | **Jornada guiada de autorreflexão.** |

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## Estrutura do repositório

<details>
<summary><strong>Ver estrutura de pastas documentada</strong></summary>

```
backend/     Servidor Python, esquema SQLite e testes
frontend/    Interface HTML, estilos, scripts e imagens
docs/        Documentação técnica, identidade visual, backlog e referências
data/        Banco local e identificador da credencial nas instalações com SQLCipher
archive/     Versões históricas para consulta
```

Ao atualizar uma instalação existente, encerre o servidor e faça backup da pasta de dados antiga. Transfira seus arquivos para a pasta de dados da raiz antes da primeira execução. A mudança do cookie exige um novo login.

Na v4, o banco fica em `data/`. As versões anteriores têm armazenamento próprio.

</details>

## Testes

<details>
<summary><strong>Ver comando e informações da suíte de testes</strong></summary>

A pasta da v4 contém testes automatizados de autenticação, permissões, turmas e matrículas, visibilidade de dados e outras regras do servidor. Para executá-los, use:

```
python backend/tests/test_permissoes.py
```

Os testes criam um banco temporário e não devem alterar o banco de desenvolvimento. A suíte verifica também o contexto de acesso da Lia, a busca de matérias e o tratamento de falhas da reformulação.

Para validar a matrícula pelo navegador, instale Node.js 22 e execute, a partir da raiz, com Python no PATH:

```bash
cd backend/tests
npm ci
npx --no-install playwright-core install chromium
python executar_navegador.py
```

O teste cria uma turma em um banco temporário, cadastra um estudante pela interface, aprova a matrícula em uma sessão de professor e consulta a política na sessão do estudante. Também exercita a troca de disciplina na conversa, a navegação por perfil, a interação com o menu e os estados de envio do chat. O GitHub Actions executa as verificações `permissoes`, `navegador` e `changelog` nos pull requests.

</details>

> [!IMPORTANT]
> Isso não substitui uma auditoria de segurança, testes de carga, validação de acessibilidade ou teste de implantação pública.

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## Dados e publicação no GitHub

> [!WARNING]
> O sistema guarda dados no arquivo SQLite local. Antes de enviar o repositório ao GitHub:

- Não inclua bancos de dados com dados reais, respostas de estudantes, anotações, senhas, tokens ou outros segredos.

- Revise se arquivos `.db`, `.db-wal` e `.db-shm`, arquivos de configuração local e variáveis secretas estão excluídos do versionamento.

- Use apenas dados fictícios em capturas de tela, demonstrações e bancos de exemplo.

- Não coloque `ADMIN_PASSWORD` nem outras credenciais no código, no histórico de commits, em screenshots ou neste README.

> [!IMPORTANT]
> Na tela de uso responsável, o rascunho fica em memória enquanto a página está aberta. Para guardar uma cópia, use **Baixar declaração** antes de recarregar ou fechar a página. Essas respostas são declarações dos próprios estudantes: não comprovam fatos, autoria ou uso de IA e não devem ser tratadas como decisões disciplinares automáticas. Antes de qualquer piloto com estudantes, é necessário definir finalidade, aviso de privacidade, controle de acesso, retenção e descarte dos dados.

## Acessibilidade

No desktop, você pode recolher o menu ou ajustar sua largura arrastando a borda. Com o separador em foco, use as setas para a esquerda e a direita. O chat identifica o remetente e indica quando a Lia está preparando uma resposta.

> [!NOTE]
> O repositório inclui um componente separado de preferências de apresentação, com opções como tema, tamanho da fonte, espaçamento, sublinhado de links, redução de movimento e alto contraste. Há referências de projeto a WCAG 2.2 e eMAG; a existência dessas opções e referências **não significa que o sistema esteja certificado ou que sua conformidade tenha sido validada**. São necessários testes automáticos e manuais, incluindo teclado, leitores de tela, contraste e avaliação com pessoas com deficiência.

<p align="center">
  <img src="docs/identidade-visual/assets/readme/divider.svg" alt="Separador visual entre as seções do README" width="1200">
</p>

## Próximos passos recomendados

1. Validar os fluxos de cadastro e recuperação de acesso com estudantes e professores.

1. Definir e documentar regras de privacidade, retenção e descarte das respostas e anotações.

1. Revisar configuração de segredos, HTTPS, sessões e implantação antes de qualquer acesso externo.

1. Planejar hospedagem com armazenamento persistente, backups e testes de restauração.

1. Ampliar testes de segurança, acessibilidade, usabilidade e implantação.

1. Atualizar o backlog para refletir as implementações e pendências reais.

## Licença

> [!WARNING]
> A situação da licença de distribuição está registrada em [LICENSE](LICENSE).

<p align="center">
  <strong>IaTellect — Políticas acadêmicas de uso de IA</strong><br>
  Projeto acadêmico — CESAR School
</p>

## Configuração e distribuição

Consulte [.env.example](.env.example) para conhecer as variáveis. Configure-as no ambiente do processo antes de executar o servidor. O Python lê essas variáveis diretamente.

Para gerar um ZIP da versão registrada no commit atual, execute na raiz:

    git archive --format=zip --prefix=Projeto-Plataforma-IaTellect/ --output=../IaTellect-distribuicao.zip HEAD

Consulte as [orientações de segurança](SECURITY.md) e o [inventário de dados e retenção](docs/tecnica/privacidade.md) antes de configurar uma instalação compartilhada.
