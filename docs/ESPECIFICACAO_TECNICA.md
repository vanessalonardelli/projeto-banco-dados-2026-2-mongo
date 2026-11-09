# Especificação técnica — C2 Banco de Dados

Disciplina: Banco de Dados — FAESA, semestre 2026/2.
Professor: Howard Roatti.
Tema: Sistema de Manutenção de Equipamentos.
Entrega: 30/10/2026.

## Ambiente e estrutura

Aplicação de console em Python, com Oracle Database 21c XE e driver `python-oracledb`, executável em Linux na VM da disciplina. As dependências são declaradas em `src/requirements.txt`; o arquivo da raiz referencia essa lista. A configuração local da conexão utiliza `.env` ou variáveis de ambiente. As instruções de instalação e execução estão no [README](README.md).

A versão integrada está na branch `main`. O módulo de manutenções foi incorporado pelo Pull Request #1 em 29/10/2026.

## Modelo relacional

### FORNECEDORES

| Campo | Tipo Oracle | Restrições |
|---|---|---|
| id_fornecedor | INTEGER | PK, NOT NULL |
| nome | VARCHAR2(255) | NOT NULL |
| cnpj | VARCHAR2(14) | UNIQUE, NOT NULL |
| telefone | VARCHAR2(20) | NOT NULL |
| email | VARCHAR2(255) | NOT NULL |

### EQUIPAMENTOS

| Campo | Tipo Oracle | Restrições |
|---|---|---|
| id_equipamento | INTEGER | PK, NOT NULL |
| id_fornecedor | INTEGER | FK para FORNECEDORES, NOT NULL |
| nome | VARCHAR2(255) | NOT NULL |
| modelo | VARCHAR2(255) | NOT NULL |
| numero_serie | VARCHAR2(50) | UNIQUE, NOT NULL |
| data_aquisicao | DATE | NOT NULL |

### MANUTENCOES

| Campo | Tipo Oracle | Restrições |
|---|---|---|
| id_manutencao | INTEGER | PK, NOT NULL |
| id_equipamento | INTEGER | FK para EQUIPAMENTOS, NOT NULL |
| data_manutencao | DATE | NOT NULL |
| tipo_manutencao | VARCHAR2(20) | NOT NULL |
| status | VARCHAR2(20) | NOT NULL |
| descricao | VARCHAR2(255) | NOT NULL |
| custo | NUMBER(9,2) | NOT NULL |

Os relacionamentos são FORNECEDORES 1:N EQUIPAMENTOS e EQUIPAMENTOS 1:N MANUTENCOES. Cada equipamento referencia um fornecedor e cada manutenção referencia um equipamento. O fornecedor da manutenção é obtido pelo equipamento.

As chaves são geradas por `seq_fornecedores`, `seq_equipamentos` e `seq_manutencoes`. O script de criação é [sql/create_tables_manutencao.sql](sql/create_tables_manutencao.sql), destinado à preparação inicial de um schema vazio.

## Organização do código

| Localização | Função |
|---|---|
| src/model/ | Modelos Fornecedor, Equipamento e Manutencao |
| src/controller/ | Operações de cadastro, consulta, atualização e exclusão |
| src/conexion/oracle_queries.py | Conexão e execução de SQL no Oracle |
| src/view/menu_manutencoes.py | Entrada de dados e confirmação das manutenções |
| src/utils/config.py | Textos dos menus e consulta de contagem |
| src/utils/splash_screen.py | Identificação do sistema, integrantes e contagens |
| src/reports/relatorios.py | Carregamento e apresentação dos relatórios |
| src/principal.py | Fluxo principal e integração das três entidades |
| sql/ | Script de criação das tabelas |
| src/sql/ | Consultas dos dois relatórios |
| tests/ | Testes unitários e testes de integração com Oracle |

Os modelos possuem getters, setters e `to_string()`. Equipamento mantém uma associação a Fornecedor; Manutencao mantém uma associação a Equipamento. As consultas da aplicação utilizam SQL textual explícito, sem ORM.

## Funcionalidades

- Tela inicial com nome da aplicação, integrantes, professor, disciplina, semestre e contagem das três tabelas.
- Menus de relatórios, inserção, atualização, remoção e saída, com submenus das entidades.
- Repetição das operações e retorno ao menu principal.
- Listagem de identificadores e campos descritivos antes de atualizar ou remover.
- Confirmação de exclusão e confirmação adicional para remover registros dependentes.
- Exibição do registro atualizado e tratamento de entradas inválidas e erros de conexão.
- Relatório de custo por equipamento, com agregação e GROUP BY.
- Relatório de manutenções com equipamento e fornecedor, com JOIN.

## Distribuição das contribuições

| Integrante | Contribuições principais |
|---|---|
| Vanessa Lonardelli | Modelagem, diagrama relacional e script SQL; classe e controladora de fornecedores; menus e splash screen; correção da conexão com o Oracle (oracledb e XEPDB1); testes gerais do sistema; revisão do README e da estrutura; PROMPTS.md |
| Carlos Henrique | Classe e controladora de equipamentos; relatório com GROUP BY; README |
| Lucas Aguiar | Classe e controladora de manutenções; relatório com JOIN; integração no principal.py; testes automatizados; documentação de apoio; vídeo demonstrativo |

As contribuições efetivas podem ser consultadas no histórico do repositório. O registro de uso de IA está em [PROMPTS.md](PROMPTS.md).

## Validação e entregáveis

Na validação documentada de 28/10/2026 foram aprovados 52 testes unitários, 12 testes Oracle de manutenções e 3 testes completos, com 22 execuções reais do programa. Na conferência de 29/10/2026, os 52 testes unitários passaram novamente; os 15 testes dependentes do Oracle não foram reexecutados nessa sessão. Os detalhes estão no [guia técnico](docs/MANUTENCOES_LUCAS.md).

O código-fonte, o script SQL, o diagrama relacional e o README estão disponíveis no repositório. O vídeo demonstrativo permanece pendente de publicação e inclusão do link no README. A entrega no AVA utiliza o link do GitHub, conforme o edital.
