# Módulo de manutenções e integração

O módulo de manutenções utiliza a conexão Oracle e os modelos compartilhados do Sistema de Manutenção de Equipamentos. A implementação foi integrada à branch `main` pelo Pull Request #1 em 29/10/2026.

## Arquivos e responsabilidades

| Arquivo | Função |
|---|---|
| src/model/manutencoes.py | Modelo Manutencao, associação a Equipamento, validações, getters, setters e to_string |
| src/controller/controller_manutencao.py | Consulta, existência, listagem, inserção, atualização e exclusão de manutenções |
| src/view/menu_manutencoes.py | Entrada dos dados, listagem e confirmação de exclusão |
| sql/relatorio_manutencoes.sql | Relatório JOIN entre manutenção, equipamento e fornecedor |
| src/principal.py | Integração das três entidades e controle dos menus |
| src/reports/relatorios.py | Carregamento das consultas GROUP BY e JOIN |

## Modelo e persistência

A classe `Manutencao` representa os atributos de `sql/create_tables_manutencao.sql`. O equipamento é um objeto associado, e seu fornecedor é recuperado pela controladora de equipamentos. A manutenção não possui chave estrangeira direta para fornecedor.

A data é representada por `datetime.date` e o custo por `decimal.Decimal`. Os textos obrigatórios respeitam os tamanhos dos campos. IDs devem ser inteiros positivos; a chave de uma nova manutenção é gerada pela sequência `seq_manutencoes.NEXTVAL` e atribuída ao objeto após a confirmação da inserção. Atualizações preservam a chave primária.

O custo deve caber em `NUMBER(9,2)`, sem fração de centavo. O esquema permite valores negativos e não define uma lista fechada de status ou tipos de manutenção. As validações seguem essas regras, incluindo o tratamento de entradas numéricas extremas.

As consultas da aplicação utilizam SQL textual explícito, conforme o padrão adotado no projeto, com validação de IDs, formatação de datas e custos e escape de aspas em textos. Não há ORM. A chave estrangeira do equipamento é conferida antes da gravação e permanece protegida pela restrição do Oracle.

A controladora de manutenções confirma as operações com commit e executa rollback em caso de erro de gravação. Falhas de conexão e de rollback são tratadas sem substituir a mensagem do erro original.

## Integração

A busca do equipamento utiliza `Controller_Equipamento().busca_equipamento(oracle, id)`. A conexão compartilhada é `OracleQueries`, em `src/conexion/oracle_queries.py`.

O programa principal utiliza fornecedores, equipamentos e manutenções, com perguntas de repetição, retorno aos menus, confirmação de exclusão e tratamento de entradas inválidas. Os relatórios utilizam somente as consultas atuais de `sql/`, com caminhos resolvidos a partir dos arquivos da aplicação.

Os modelos de fornecedores e equipamentos, a modelagem, os menus e o relatório GROUP BY existentes foram preservados na integração.

## Execução

A preparação inicial do ambiente e a configuração local do Oracle estão no [README](../README.md). A partir da raiz do projeto:

```bash
source .venv/bin/activate
cd src
python3 principal.py
```

## Validação

Resultados registrados na VM em 28/10/2026:

| Grupo de testes | Aprovados |
|---|---|
| Modelo de manutenções | 11 |
| Controladora de manutenções | 17 |
| Telas de manutenções | 10 |
| OracleQueries | 5 |
| Programa principal e menus | 9 |
| Manutenções no Oracle | 12 |
| Sistema completo com Oracle | 3 |
| Total | 67 |

Os três testes completos realizaram 22 execuções do programa e verificaram os efeitos no banco. A cobertura inclui CRUD das três entidades, confirmações e cancelamentos, proteção de chaves estrangeiras, exclusão de dependentes após confirmação, relatórios, repetição de operações e entradas inválidas.

Em 29/10/2026, os 52 testes unitários foram executados novamente e aprovados. Os 15 testes dependentes do Oracle não foram reexecutados nessa sessão.

Para os testes unitários, a partir da raiz do projeto:

```bash
source .venv/bin/activate
python3 -m unittest discover -s tests -t . -v
```

Os testes de integração com Oracle ficam desativados por padrão e exigem um schema exclusivo, separado do banco de utilização normal. As verificações dessa configuração estão em [tests/oracle_ambiente.py](../tests/oracle_ambiente.py). O preparo em [tests/preparar_oracle.py](../tests/preparar_oracle.py) é destinado exclusivamente a um schema de testes vazio.

## Documentação e demonstração

- [Registro de uso de IA](../PROMPTS.md)
- [Especificação técnica](ESPECIFICACAO_TECNICA.md)
- [Roteiro de vídeo](ROTEIRO_VIDEO.md)

O vídeo deve demonstrar o objetivo da aplicação e todos os menus em funcionamento. Seu link será incluído no README após a publicação no YouTube.
