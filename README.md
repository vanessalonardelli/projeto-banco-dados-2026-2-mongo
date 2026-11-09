# Sistema de Manutenção de Equipamentos

Projeto acadêmico de integração entre linguagem de programação e banco de dados para a disciplina de Banco de Dados. O sistema gerencia fornecedores, equipamentos e manutenções, com operações de cadastro, consulta, atualização, exclusão e relatórios.

- **Disciplina:** Banco de Dados
- **Professor:** Howard Roatti
- **Semestre:** 2026/2

## Integrantes

- Vanessa Lonardelli 
- Lucas Aguiar 
- Carlos Henrique Fraga

## Tecnologias utilizadas

- **Linguagem:** Python 3.12
- **Banco de dados:** Oracle Database 21c XE (contêiner Docker da VM da disciplina)
- **Sistema operacional:** Linux (VM da disciplina, Ubuntu 24.04)
- **Bibliotecas:** oracledb (conexão com o Oracle) e pandas (exibição das consultas)

## Execução no Linux

Requisitos: VM da disciplina com Python 3.12, suporte a ambientes virtuais e Oracle Database 21c XE em execução, com o serviço XEPDB1 acessível.

### 1. Iniciar o Oracle

Na VM, inicie o contêiner do Oracle:

```bash
cd ~/database_services
docker compose up -d oracle
```

Aguarde a mensagem `DATABASE IS READY TO USE!`, que pode ser acompanhada com:

```bash
docker compose logs -f oracle
```

Pressione `Ctrl + C` para sair da visualização dos logs.

### 2. Preparar o ambiente Python

Abra um terminal na raiz da pasta do projeto e execute, na ordem:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### 3. Preparar o banco de dados

Na primeira instalação, conecte-se ao schema `labdatabase` pelo SQL Developer ou pelo DBeaver (host `localhost`, porta `1521`, service name `XEPDB1`). Abra [sql/create_tables_manutencao.sql](sql/create_tables_manutencao.sql) e execute o arquivo como script. Ele cria as três tabelas, os relacionamentos e as sequências, insere registros de exemplo e confirma a transação.

Execute esse script somente em um schema vazio, com permissão para criar tabelas e sequências. Se as tabelas já estiverem preparadas, siga para a configuração da conexão, preservando os dados existentes.

### 4. Configurar a conexão

Na raiz do projeto, crie a configuração local a partir do modelo:

```bash
cp -n .env.example .env
chmod 600 .env
```

Edite o arquivo `.env` (o arquivo sem `.example` no nome), informando o usuário `labdatabase`, a senha do labdatabase da VM da disciplina e o endereço do serviço Oracle:

```dotenv
ORACLE_USER=labdatabase
ORACLE_PASSWORD=senha_do_labdatabase
ORACLE_DSN=127.0.0.1:1521/XEPDB1
```

Variáveis de ambiente com esses nomes têm prioridade sobre o `.env`. Mantenha as credenciais apenas na configuração local; `.env` e `.venv/` são ignorados pelo Git.

### 5. Iniciar a aplicação

Com o banco disponível, execute a partir da raiz do projeto:

```bash
source .venv/bin/activate
cd src
python3 principal.py
```

Nas próximas execuções, basta iniciar o Oracle (passo 1) e repetir este passo; a instalação das dependências e a criação das tabelas não precisam ser refeitas.

## Utilização

A tela inicial apresenta o nome do sistema, os integrantes, o professor, a disciplina e a quantidade de registros em cada tabela. O menu principal oferece relatórios, inserção, atualização, remoção e saída. Os submenus permitem escolher fornecedores, equipamentos ou manutenções, repetir operações e retornar ao menu principal.

Cadastre primeiro o fornecedor, depois o equipamento e, por fim, a manutenção. Os IDs são gerados por sequências Oracle. Para atualizar ou remover, selecione o registro listado e siga as solicitações do menu. A exclusão solicita confirmação; quando houver registros relacionados, há uma confirmação adicional. Para preservar os registros dependentes, responda `N`.

Os relatórios disponíveis são:

- **Custo Total de Manutenções por Equipamento:** utiliza agrupamento (`GROUP BY`) para mostrar a quantidade de manutenções e o custo total por equipamento.
- **Manutenções com Equipamento e Fornecedor:** utiliza junção (`JOIN`) para apresentar os dados relacionados das três tabelas.

As consultas dos relatórios estão na pasta `src/sql/`.

## Testes realizados

Testes manuais executados na VM da disciplina, com o Oracle em execução, em 29/10/2026:

| Funcionalidade | Cenário testado | Resultado |
|---|---|---|
| Tela inicial | Exibição dos integrantes e da contagem de registros das três tabelas | Aprovado |
| Relatórios | Custo total por equipamento (`GROUP BY`) e manutenções com equipamento e fornecedor (`JOIN`) | Aprovado |
| Inserir | Inserção nas três tabelas e pergunta para inserir mais registros | Aprovado |
| Inserir | Recusa de CNPJ já cadastrado e de equipamento inexistente | Aprovado |
| Atualizar | Atualização nas três tabelas com exibição do registro atualizado | Aprovado |
| Remover | Remoção com confirmação e retorno ao menu ao responder `N` | Aprovado |
| Remover | Bloqueio da exclusão de equipamento com manutenções (FK) | Aprovado |
| Remover | Exclusão em cascata de fornecedor com equipamento, após confirmação | Aprovado |
| Menu | Opção inválida e saída do sistema | Aprovado |

### Testes automatizados

Para executar os testes unitários, abra um terminal na raiz do projeto:

```bash
source .venv/bin/activate
python3 -m unittest discover -s tests -t . -v
```

Os testes de integração com Oracle utilizam configuração separada e não são necessários para iniciar a aplicação. Os detalhes estão na [documentação técnica](docs/MANUTENCOES_LUCAS.md).

## Documentação

- [Diagrama relacional](docs/diagrama_relacional_manutencao.png)
- [Script de criação do banco](sql/create_tables_manutencao.sql)
- [Registro de uso de IA](PROMPTS.md)
- [Roteiro de demonstração](docs/ROTEIRO_VIDEO.md)

## Vídeo demonstrativo

[Link do YouTube.](https://www.youtube.com/watch?v=i2YcSFEKxT0)