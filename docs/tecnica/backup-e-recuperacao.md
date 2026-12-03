# Backup e recuperação no Windows

A instalação protegida usa SQLCipher para o banco e uma credencial genérica do usuário do Windows para a chave. O arquivo `data/.sqlcipher-id` guarda somente o identificador da credencial. Uma instalação nova sem esse marcador usa SQLite convencional. O backup do código, inclusive um clone do Git, não inclui os dados nem as chaves.

## Iniciar e conferir

Use esta versão do backend. No mesmo Python que executa a plataforma, instale o driver com `python -m pip install -r backend/requirements-sqlcipher.txt`. Depois execute `python backend/server.py`. A senha do administrador existente continua válida. Para redefini-la, execute `python backend/server.py --reset-admin`.

## Fazer backup

Escolha uma pasta privada fora do repositório. Execute `python backend/backup_banco.py "CAMINHO_DA_NOVA_SUBPASTA"` para produzir `banco.sqlcipher` e `banco.id`. O comando exporta uma transação consistente, verifica integridade, cifra e chaves estrangeiras, e exige um destino novo. Copie o resultado para mídia externa confiável. Conserve a chave de recuperação separada. As chaves de recuperação permitem abrir os dados; guarde-as em um gerenciador de senhas ou mídia protegida.

## Restaurar em uma instalação separada

1. Use uma cópia desta versão com o servidor parado e o driver instalado. Mantenha a instalação original até validar a nova.
2. Crie uma pasta `data` restrita ao operador, SYSTEM e administradores. Copie `banco.sqlcipher` para `data/Banco de Dados SQLite.db` e `banco.id` para `data/.sqlcipher-id`. Faça isso em um destino novo, sem sobrescrever dados existentes.
3. Com a mesma conta do Windows que executará o serviço, abra **Gerenciador de Credenciais → Credenciais do Windows → Adicionar uma credencial genérica**. O endereço é `IaTellect/SQLite/` seguido pelo identificador de `banco.id`. Informe o usuário `IaTellect` e, no campo Senha, a chave hexadecimal de 64 caracteres do arquivo de recuperação do banco.
4. Inicie o servidor, confira a rota de saúde, o login e as consultas permitidas para a conta de teste. A chave da Groq é separada e opcional.
5. Para os arquivos históricos `.gpg`, use GnuPG e a frase de recuperação **dos arquivos** no prompt privado. Ao restaurar esses itens você volta a ter conteúdo legível. Restaure apenas em pasta protegida. Um ZIP de versões antigas pode conter dados e senhas.

As credenciais não devem aparecer em comandos, prints, logs, commits ou pacotes distribuídos.
