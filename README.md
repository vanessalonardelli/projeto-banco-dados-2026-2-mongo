# Sistema de Manutenção de Equipamentos

Projeto acadêmico de integração entre linguagem de programação e banco de dados não relacional para a disciplina de Banco de Dados. O sistema gerencia fornecedores, equipamentos e manutenções, com operações de cadastro, consulta, atualização, exclusão e relatórios.

Esta é a versão da C3, com o MongoDB. Ela reaproveita o projeto da C2, feito com Oracle, e troca as consultas SQL por comandos do MongoDB. Os dados iniciais vêm do Oracle, copiados por um script de migração.

- **Disciplina:** Banco de Dados
- **Professor:** Howard Roatti
- **Semestre:** 2026/2

## Integrantes

- Vanessa Lonardelli
- Lucas Aguiar
- Carlos Henrique Fraga

## Tecnologias utilizadas

- **Linguagem:** Python 3.12
- **Banco de dados:** MongoDB (contêiner Docker da VM da disciplina)
- **Banco de origem dos dados:** Oracle Database 21c XE (projeto da C2, usado somente pelo script de migração)
- **Sistema operacional:** Linux (VM da disciplina, Ubuntu 24.04)
- **Bibliotecas:** pymongo (conexão com o MongoDB), oracledb (leitura do Oracle na migração) e pandas (exibição das consultas)

## Execução no Linux

Requisitos: VM da disciplina com Python 3.12, suporte a ambientes virtuais e os contêineres do Oracle e do MongoDB.

### 1. Iniciar o Oracle e o MongoDB

Na VM, inicie os dois contêineres:

```bash
cd ~/database_services
docker compose up -d oracle
docker compose up -d mongo
```

O Oracle é necessário apenas para a migração dos dados (passo 5). Aguarde a mensagem `DATABASE IS READY TO USE!`, que pode ser acompanhada com:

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

### 3. Preparar o Oracle (somente se as tabelas da C2 ainda não existirem)

A migração lê as tabelas criadas na C2. Se elas ainda não existirem no schema `labdatabase`, conecte-se pelo SQL Developer ou pelo DBeaver (host `localhost`, porta `1521`, service name `XEPDB1`), abra [sql/create_tables_manutencao.sql](sql/create_tables_manutencao.sql) e execute o arquivo como script. Ele cria as três tabelas, os relacionamentos e as sequências e insere registros de exemplo.

Execute esse script somente em um schema vazio. Se as tabelas já existirem, siga para o próximo passo.

### 4. Configurar as conexões

Na raiz do projeto, crie a configuração local a partir do modelo:

```bash
cp -n .env.example .env
chmod 600 .env
```

Edite o arquivo `.env` (o arquivo sem `.example` no nome) e preencha as linhas do Oracle e do MongoDB:

```dotenv
ORACLE_USER=labdatabase
ORACLE_PASSWORD=senha_do_labdatabase
ORACLE_DSN=127.0.0.1:1521/XEPDB1
MONGO_USER=usuario_do_mongodb
MONGO_PASSWORD=senha_do_mongodb
MONGO_HOST=localhost
MONGO_PORT=27017
MONGO_DB=manutencao_equipamentos
```

No MongoDB, use o usuário `mongoadmin` e a senha indicados no arquivo `AMBIENTE.txt` da VM da disciplina. O usuário `labdatabase`, usado no projeto de exemplo do professor, não existe no MongoDB da VM. Variáveis de ambiente com esses nomes têm prioridade sobre o `.env`. Mantenha as credenciais apenas na configuração local; `.env` e `.venv/` são ignorados pelo Git.

### 5. Migrar os dados do Oracle para o MongoDB

Com o Oracle e o MongoDB ligados, execute o script de migração uma vez:

```bash
source .venv/bin/activate
cd src
python3 createCollectionsAndData.py
```

O script cria as coleções `fornecedores`, `equipamentos` e `manutencoes`, com os mesmos nomes das tabelas da C2. Depois, copia cada registro do Oracle como um documento e cria índices únicos para os IDs, o CNPJ e o número de série.

Atenção: o script apaga e recria as coleções. Execute-o novamente apenas se quiser voltar aos dados do Oracle, descartando o que foi alterado no MongoDB.

### 6. Iniciar a aplicação

Com o MongoDB disponível, execute a partir da raiz do projeto:

```bash
source .venv/bin/activate
cd src
python3 principal.py
```

Nas próximas execuções, basta iniciar o MongoDB (`docker compose up -d mongo`) e repetir este passo. O Oracle não é necessário para usar a aplicação.

## Utilização

A tela inicial apresenta o nome do sistema, os integrantes, o professor, a disciplina e a quantidade de documentos em cada coleção. O menu principal oferece relatórios, inserção, atualização, remoção e saída. Os submenus permitem escolher fornecedores, equipamentos ou manutenções, repetir operações e retornar ao menu principal.

Cadastre primeiro o fornecedor, depois o equipamento e, por fim, a manutenção. Os IDs são numéricos e gerados pela aplicação: o próximo ID é o maior existente na coleção mais um, já que o MongoDB não tem sequências. Para atualizar ou remover, selecione o documento listado e siga as solicitações do menu.

A exclusão solicita confirmação. Como o MongoDB não tem chave estrangeira, a aplicação verifica se há documentos relacionados em outra coleção, como manutenções de um equipamento. Nesse caso, pede uma confirmação adicional para removê-los também. Para preservar os documentos dependentes, responda `N`.

Os relatórios disponíveis são:

- **Custo Total de Manutenções por Equipamento:** usa o pipeline de agregação com `$group` (equivalente ao `GROUP BY`) para mostrar a quantidade de manutenções e o custo total de cada equipamento.
- **Manutenções com Equipamento e Fornecedor:** usa o pipeline de agregação com `$lookup` (equivalente ao `JOIN`) para juntar as três coleções e apresentar os dados relacionados.

## Testes realizados

Testes manuais executados na VM da disciplina, com o MongoDB em execução, em 18/11/2026:

| Funcionalidade | Cenário testado | Resultado |
| --- | --- | --- |
| Migração | Criação das três coleções com os dados do Oracle e dos índices únicos | Aprovado |
| Tela inicial | Exibição dos integrantes e da contagem de documentos das três coleções | Aprovado |
| Relatórios | Custo por equipamento (`$group`) e manutenções com equipamento e fornecedor (`$lookup`) | Aprovado |
| Inserir | Inserção nas três coleções e pergunta para inserir mais documentos | Aprovado |
| Inserir | Recusa de CNPJ e de número de série já cadastrados | Aprovado |
| Atualizar | Atualização nas três coleções com exibição do documento atualizado | Aprovado |
| Remover | Remoção com confirmação e retorno ao menu ao responder `N` | Aprovado |
| Remover | Bloqueio da exclusão de equipamento com manutenções | Aprovado |
| Remover | Exclusão em cascata de fornecedor com equipamento, após confirmação | Aprovado |
| Menu | Opção inválida e saída do sistema | Aprovado |

## Testes

Para executar os testes unitários, abra um terminal na raiz do projeto:

```bash
source .venv/bin/activate
python3 -m unittest discover -s tests -t . -v
```

Os detalhes dos testes estão na [documentação técnica](docs/MANUTENCOES_LUCAS.md).

## Documentação

- [Diagrama relacional](docs/diagrama_relacional_manutencao.png)
- [Script de criação das tabelas no Oracle (origem da migração)](sql/create_tables_manutencao.sql)
- [Script de migração e criação das coleções](src/createCollectionsAndData.py)
- [Registro de uso de IA](PROMPTS.md)
- [Roteiro de demonstração](docs/ROTEIRO_VIDEO.md)

## Vídeo demonstrativo

[Assistir ao vídeo demonstrativo no YouTube](https://youtu.be/ZCocDU3MUTc)
