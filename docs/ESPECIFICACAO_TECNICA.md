# Especificação técnica — C3 Banco de Dados

FAESA — 2026/2. Professor: Howard Roatti. Tema: Sistema de Manutenção de Equipamentos.

## Armazenamento e referências

Aplicação de console Python com PyMongo e MongoDB. O Oracle da C2 é a origem da migração; o uso normal da aplicação C3 consulta e grava no MongoDB. Configuração local em `.env` ou variáveis de ambiente, sem versionamento de credenciais.

| Coleção | Identificador | Referências | Campos adicionais |
|---|---|---|---|
| fornecedores | id_fornecedor | — | nome, cnpj, telefone, email |
| equipamentos | id_equipamento | id_fornecedor | nome, modelo, numero_serie, data_aquisicao |
| manutencoes | id_manutencao | id_equipamento | data_manutencao, tipo_manutencao, status, descricao, custo |

As referências seguem o modelo relacional original. No MongoDB a aplicação verifica a existência dos pais e confirma exclusões de dependentes. Índices únicos protegem os identificadores, CNPJ e número de série. Datas são gravadas como BSON datetime, custo como número; a classe Manutencao usa date e Decimal para validação. Não há ORM. A estratégia maior ID + 1 acompanha o código do grupo e tem limitação de concorrência.

## Componentes e contribuições

| Integrante | Escopo técnico |
|---|---|
| Vanessa Lonardelli | Conexão MongoDB, migração e coleções/índices, fornecedores e splash |
| Carlos Henrique | Equipamentos e relatório de custo por equipamento com agregação |
| Lucas Aguiar | Manutenções, relatório com relacionamentos, integração do principal, testes, documentação de apoio e vídeo |

A atribuição acima descreve a divisão de trabalho; somente o histórico efetivamente publicado comprova os commits. A contribuição C3 de Lucas foi validada na VM e aguarda publicação.

`src/reports/relatorios.py` apresenta custo por equipamento com `$lookup`, `$group`, contagem e soma; o relatório de manutenções usa dois `$lookup` e `$unwind` para combinar as três coleções. Os menus permitem inserir, atualizar, remover, repetir operações, cancelar e consultar relatórios.

A migração original em `src/createCollectionsAndData.py` foi preservada. O preparo alternativo em `scripts/preparar_c3.py` lê o Oracle local sem solicitar senha e só carrega um MongoDB vazio. Não realiza migração destrutiva nem modifica a origem. O [guia de manutenções](MANUTENCOES_LUCAS.md) detalha limitações e testes.

## Validação e entrega

68 testes aprovados no ambiente de desenvolvimento, incluindo 10 testes em MongoDB real 7.0.16. Falta validar o ambiente MongoDB 4.4/Oracle da VM, publicar a contribuição e gravar o vídeo. Os testes de integração usam um banco temporário exclusivo e nunca o banco normal do projeto. O registro de apoio de IA está em [PROMPTS.md](../PROMPTS.md). Requisitos e prazos devem seguir a atividade atual no AVA.


## Validação final na VM — 17/11/2026

Os 74 testes passaram na VM com MongoDB 4.4. Foi criada a origem de demonstração LUCAS_C3_DEMO_75BACDB1 usando o SQL versionado do grupo, e seus dados foram migrados do Oracle para o MongoDB: 3 fornecedores, 4 equipamentos e 5 manutenções. Os dois relatórios foram conferidos no programa: Impressora com 2 manutenções e custo total 430,50; relatório de relacionamentos com os 5 registros esperados. Publicação da contribuição e vídeo permanecem pendentes.
