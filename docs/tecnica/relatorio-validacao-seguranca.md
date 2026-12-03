# Relatório de validação e pendências de segurança

**02/12/2026 · Branch local `fix/credencial-groq-windows` · Base `2a04867` · Main remota consultada `b8311f3`**

## O que foi verificado

- Na etapa de regressão, passaram localmente 179 verificações de permissões e funcionamento, 5 testes de contenção e 1 fluxo de navegador. A Groq foi simulada.
- Nesta revisão, passou o novo teste reproduzível de backup. Ele usa SQLCipher real, chave fictícia e cofre simulado. O teste restaura um registro em outra pasta, verifica a integridade, exige que a leitura sem chave falhe e conserva o backup quando o destino já existe. Para repetir em um processo separado, instale o driver de `backend/requirements-sqlcipher.txt` e execute `python -B backend/tests/test_backup_sqlcipher.py -v`.
- O workflow inclui o teste em Windows com Python 3.12. Foi confirmada a disponibilidade do pacote binário para essa combinação. A execução no GitHub depende da publicação de um PR.
- Em `data/`, o único arquivo rastreado é `.gitkeep`. O Git ignora o caminho do banco e o marcador SQLCipher desta instalação. Essa verificação de caminhos não equivale a uma varredura de segredos em todo o histórico.

## Plano registrado antes da integração

| Prioridade | Ação e responsável | Critério para encerrar |
|---|---|---|
| P0 · recuperação do banco real | O responsável pelo notebook guarda o backup cifrado fora do equipamento e a chave de recuperação em local separado. Em instalação isolada, segue o guia de backup e recuperação. | Recuperar a cópia externa com a chave guardada, confirmar integridade e uma consulta autorizada. Registrar data e resultado, sem incluir credenciais ou dados acadêmicos. |
| P1 · preparar a branch | Revisar as mudanças locais e os novos arquivos, conferir o diff preparado e fazer o commit na branch de segurança. | O commit inclui código, testes, documentação e changelog previstos. Banco, chaves e arquivos de recuperação ficam fora. |
| P1 · integrar a main | Incorporar os quatro commits que a main remota já tem, após preservar o trabalho local. Revisar especialmente `CHANGELOG.md`, `backend/app/routes/lia.py` e `backend/tests/test_permissoes.py`, alterados nos dois lados. | As alterações de ambos os lados são preservadas e as suítes passam novamente na versão integrada. A sobreposição de arquivos, por si só, não prova conflito de merge. |
| P1 · revisão e publicação | Publicar a branch e abrir PR para revisão. | GitHub Actions aprova permissões/contenção, navegador, changelog e backup no Windows. Registrar os resultados do commit final antes do merge. |
| P2 · distribuição | Se a equipe entregar um ZIP, gerar o pacote do commit aprovado e executar `python backend/verificar_pacote.py CAMINHO_DO_ZIP --commit HASH_APROVADO`. | O pacote confere com o commit entregue. A validação anterior do ZIP referente a `2a04867` vale apenas para aquela versão. |

## Limites da validação

A instalação protegida depende do marcador SQLCipher e da chave correta. Uma instalação nova sem o marcador usa SQLite convencional. Antes de inserir dados reais em outro computador, verificar qual modo foi configurado. A cópia de teste não comprova que a chave de recuperação da instalação real está disponível após a perda do notebook. A migração da chave da Groq para o cofre protege o armazenamento local; se houver evidência de divulgação anterior, revogar a chave antiga no provedor e cadastrar uma nova.

O procedimento de recuperação está em [Backup e recuperação no Windows](backup-e-recuperacao.md).

## Resultado da integração e da recuperação

A branch incorporou a main em b8311f3. Passaram 213 verificações de permissões e funcionamento, cinco testes de contenção, um teste de backup com SQLCipher e um fluxo de navegador. A resolução preservou as consultas de turma e os controles por estado de matrícula.

O operador escolheu o segundo volume fixo como único destino adicional. Uma cópia cifrada atualizada foi restaurada em pasta temporária restrita com a chave de recuperação; passaram as verificações de integridade SQLCipher, SQLite e chaves estrangeiras, além da consulta de leitura autorizada. Backup e material de recuperação residem no mesmo equipamento. A perda desse equipamento continua sem cobertura.
