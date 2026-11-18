# Manutenções — C3 MongoDB

Implementação preparada na branch de trabalho `lucas/manutencoes-mongodb`. A aplicação foi validada na VM; a publicação permanece pendente. Este documento substitui as instruções Oracle da C2 para o módulo de manutenções.

## Contribuição

- Controladora de manutenções com `find`, `insert_one`, `update_one` e `delete_one`.
- Modelo existente preservado: associação com Equipamento, `date`, custo `Decimal`, IDs positivos e validação dos campos.
- Conversão de data para BSON datetime e custo para número, no mesmo formato utilizado pela migração do grupo.
- Listagem de equipamentos antes da seleção e verificação da referência antes de inserir ou atualizar.
- Atualização preserva o ID. Inserção atribui o ID ao objeto somente após a gravação.
- Relatório de manutenções com dois `$lookup`, `$unwind`, ordenação e projeção; mantém a relação manutenção → equipamento → fornecedor.
- Programa principal trata erros MongoDB e conserva os menus e confirmações.

Os módulos de fornecedores, equipamentos, conexão MongoDB, splash e migração do grupo foram preservados. O pipeline e o método de custo por equipamento também foram preservados. A geração de IDs segue o mecanismo existente do grupo (maior ID + 1); não oferece alocação atômica para clientes simultâneos. Os índices únicos impedem IDs repetidos.

## Preparação e execução

O instalador `Aplicar_C3_Lucas.py` confere a branch, a versão dos arquivos e alterações locais antes de aplicar a contribuição. Cria um backup fora do repositório, executa os testes e chama `scripts/preparar_c3.py`. Não cria commits nem envia alterações ao GitHub.

O preparo verifica a conexão MongoDB e preserva qualquer banco que já tenha documentos. Em um banco vazio, consulta o catálogo do Oracle e confere as três tabelas e suas colunas nos esquemas disponíveis. Entre os esquemas compatíveis, dá preferência aos que possuem dados; utiliza LABDATABASE ou o usuário configurado quando correspondem a uma origem compatível. Se a seleção for ambígua, interrompe. A leitura utiliza SQL*Plus dentro do contêiner Oracle local, com autenticação do sistema operacional. Não lê nem altera senhas, usuários ou tabelas Oracle. A senha Oracle do `.env` continua válida apenas para o usuário ao qual pertence; esse caminho de preparo não a utiliza.

A origem completa é lida e validada antes da primeira gravação. A carga mantém IDs e referências e cria índices únicos. Não há `drop`, sobrescrita ou recriação de registros existentes. Como o MongoDB da VM é independente, a carga não é uma transação entre coleções: interrupção durante a gravação pode deixar carga parcial, que deve ser conferida antes de qualquer retomada. O programa não tenta completar nem apagar automaticamente um banco preenchido.

Se a origem compatível estiver vazia, o programa permite começar os cadastros; isso não constitui evidência de migração com registros. Falha na leitura interrompe o preparo e não é apresentada como sucesso.

Execução normal posterior, na raiz do projeto: `.venv/bin/python src/principal.py`.

## Verificação

Em 17/11/2026 foram aprovados 68 testes: 58 unitários e 10 de integração em MongoDB real 7.0.16, com PyMongo 4.10.1 e pandas 3.1.1 (a mesma versão instalada na VM). A integração utiliza um banco exclusivo `lucas_c3_test_<uuid>` e remove somente esse banco ao terminar. Inclui CRUD, datas e associação reais, JOIN, agrupamento 2/430,50, referência ausente, cancelamento e cascata de equipamento, preparo aditivo e fluxo do programa principal com cadastro, relatórios, alteração e exclusão.

Testes unitários: `.venv/bin/python -m unittest discover -s tests -t .`.
Integração na VM: `FAESA_MONGO_TESTS=1 .venv/bin/python -m unittest discover -s tests -t .`.
O instalador executa os dois grupos automaticamente. Sem a opção de integração, dez testes são ignorados explicitamente.

Na primeira execução na VM, os 58 testes unitários passaram, mas a integração revelou encerramento prematuro da conexão nos próprios testes. A referência a MongoQueries passou a ser mantida durante todo o teste. O erro foi reproduzido e a correção foi validada com autenticação e configuração local, sem URI alternativa: os 68 testes passaram novamente em MongoDB 7.0.16. O instalador permite atualizar a primeira versão aplicada, conferindo seu conteúdo exato antes de substituir arquivos.

A VM utiliza MongoDB 4.4; a execução final nessa versão e a leitura do Oracle via contêiner não foram verificadas no ambiente de desenvolvimento. Os operadores usados estão disponíveis em MongoDB 4.4. Os testes antigos de integração Oracle de manutenções e de sistema foram substituídos pelos testes MongoDB. O histórico da C2 permanece no Git.

## Pendências de entrega

Validar a aplicação na VM, revisar o diff, criar o commit de Lucas e abrir o pedido de integração. Depois gravar e publicar o vídeo, incluir o link no README com o responsável pelo documento e enviar a entrega pelo AVA conforme as orientações vigentes. Não declarar essas etapas como concluídas antes de executá-las.

## Conferência da origem Oracle

Na segunda execução na VM, os 68 testes passaram em MongoDB 4.4. A carga parou em ORA-00904 antes de gravar dados. A consulta usava nomes de colunas fixos em LABDATABASE sem consultar o catálogo. O preparo foi ajustado para conferir tabelas e colunas, contar registros apenas em esquemas compatíveis e selecionar a origem antes de exportar os dados. Não renomeia colunas nem altera os esquemas. A seleção ambígua interrompe a carga.

Foram acrescentados seis testes de seleção e exportação, totalizando 74 testes, incluindo dez de integração MongoDB. O teste do catálogo simula os retornos SQL*Plus; a nova leitura deve ser confirmada na VM. Os 68 testes anteriores já foram aprovados nessa VM.


## Validação final na VM — 17/11/2026

Os 74 testes passaram na VM com MongoDB 4.4. Foi criada a origem de demonstração LUCAS_C3_DEMO_75BACDB1 usando o SQL versionado do grupo, e seus dados foram migrados do Oracle para o MongoDB: 3 fornecedores, 4 equipamentos e 5 manutenções. Os dois relatórios foram conferidos no programa: Impressora com 2 manutenções e custo total 430,50; relatório de relacionamentos com os 5 registros esperados. Publicação da contribuição e vídeo permanecem pendentes.
