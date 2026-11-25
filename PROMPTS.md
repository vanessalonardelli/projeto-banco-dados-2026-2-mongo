# Registro de uso de Inteligência Artificial

Registro dos prompts utilizados com ferramentas de IA no desenvolvimento do projeto, organizado por etapa (C2 e C3) e por integrante. Os pedidos, as respostas e sua aplicação estão apresentados em resumo.

---

## C2 — Oracle

### Vanessa Lonardelli

#### Prompt 001 — Análise do edital e roteiro de execução

Fonte: Claude (Anthropic)

Pedido (resumo): Análise do edital da C2 de Banco de Dados e do tema escolhido (Sistema de Manutenção de Equipamentos), com sequenciamento das etapas do projeto em formato incremental e validação do entendimento a cada etapa.

Resposta recebida: Roteiro de execução em etapas (organização do repositório, estudo do projeto de exemplo, modelagem, script SQL, camadas model/controller/reports/utils e entregáveis) e levantamento dos requisitos de avaliação mais o  prazo de entrega.

O que foi feito com a resposta: Adotei o roteiro como ordem de trabalho e defini o Oracle como banco do projeto, por já estar instalado na VM da disciplina e ser o utilizado no exemplo do professor.

Responsável: Vanessa Lonardelli

#### Prompt 002 — Estudo do projeto de exemplo do professor

Fonte: Claude (Anthropic)

Pedido (resumo): Explicação da estrutura do repositório de exemplo.

Resposta recebida: Descrição das camadas do projeto (model, controller, conexion, sql, reports, utils e principal) e leitura guiada do diagrama, incluindo a regra de que a chave estrangeira fica na tabela do lado "N" do relacionamento.

O que foi feito com a resposta: Clonei o exemplo na VM apenas para consulta e usei a organização e a notação do diagrama como referência de padrão para o modelo do sistema.

Responsável: Vanessa Lonardelli

#### Prompt 003 — Divisão de responsabilidades do grupo

Fonte: Claude (Anthropic)

Pedido (resumo): Sugestão de divisão das entregas do edital entre os três integrantes, de forma equilibrada e com participação de todos.

Resposta recebida: Critérios de divisão (código repartido por tabela, entregas menores distribuídas e vídeo acompanhado de tarefa de código, com riscos e medidas de mitigação.

O que foi feito com a resposta: Defini a divisão preliminar do grupo: diagrama relacional e script SQL comigo, vídeo com o Lucas e README com o Henrique; código-fonte e PROMPTS.md compartilhados entre todos.

Responsável: Vanessa Lonardelli

#### Prompt 004 — Modelagem das entidades e definição dos campos

Fonte: Claude (Anthropic)

Pedido (resumo): Proposta de modelo relacional para o tema (entidades, atributos, tipos, chaves e cardinalidades), discutida tabela por tabela.

Resposta recebida: Proposta inicial com três entidades (FORNECEDORES, EQUIPAMENTOS e MANUTENCOES), com tipos de dados, restrições NOT NULL e UNIQUE e o relacionamento inicial com o fornecedor ligado às manutenções.

O que foi feito com a resposta: Avaliei e ajustei cada tabela: adotei chave primária substituta (ID) em vez do CNPJ, mantendo o CNPJ como único; incluí MODELO em EQUIPAMENTOS e STATUS em MANUTENCOES (Agendada, Em andamento ou Concluída); e defini a cadeia Fornecedor → Equipamento → Manutenção, com o fornecedor como origem do equipamento, divergindo da proposta inicial. Retirei o campo LOCALIZACAO para reduzir a complexidade dos menus.

Responsável: Vanessa Lonardelli

#### Prompt 005 — Diagrama relacional em Mermaid e versionamento

Fonte: Claude (Anthropic)

Pedido (resumo): Revisão do diagrama desenvolvido, diagnóstico de erro de sintaxe no preview, e procedimento de versionamento.

Resposta recebida: Explicação da sintaxe erDiagram, correção do erro de sintaxe (espaço entre o tipo e o tamanho em varchar (14)), revisão do diagrama com sugestões de padronização (caixa dos nomes, tamanhos de varchar, UK em número de série) e fluxo de commit.

O que foi feito com a resposta: Mantive o diagrama que escrevi, aplicando as correções de sintaxe e de padronização, e exportei a imagem PNG pelo Mermaid Preview.

Responsável: Vanessa Lonardelli

#### Prompt 006 — Script SQL de criação das tabelas

Fonte: Claude (Anthropic)

Pedido (resumo): Ajuda na criação do script  (sequences, tabelas e restrições PK, FK e UNIQUE) e de registros de teste a partir do diagrama, com instruções de execução.

Resposta recebida: Script para Oracle com três sequences, três tabelas com restrições nomeadas, registros de exemplo.

O que foi feito com a resposta: Com as sugestões, criei o script, versionei no repositório e executei no Oracle, conferindo as tabelas e os registros criados.

Responsável: Vanessa Lonardelli

#### Prompt 007 — Recuperação do ambiente e envio ao GitHub

Fonte: Claude (Anthropic)

Pedido (resumo): Diagnóstico do travamento da VM e da falha no git push, com o commit local funcionando normalmente.

Resposta recebida: Procedimento de desligamento seguro da VM e reinício do contêiner Oracle; testes de conectividade, que indicaram bloqueio de ICMP pela rede da instituição; orientação para revisar o adaptador de rede do VirtualBox; e autenticação no GitHub por token.

O que foi feito com a resposta: Reiniciei a VM e o Oracle e mantive os commits locais íntegros. Primeiro reconectei o adaptador em modo Bridge; como a falha voltou a ocorrer, troquei o adaptador para NAT, o que restabeleceu a conexão. Concluí o push autenticando pelo VS Code.

Responsável: Vanessa Lonardelli

#### Prompt 008 — Diagnóstico para continuidade do projeto

Fonte: Claude (Anthropic)

Pedido (resumo): Análise do edital e do planejamento do grupo (modelo, diagrama e script SQL) em uma nova conversa, para levantar o estado atual do projeto, as pendências e os riscos, sem alterar nada.

Resposta recebida: Diagnóstico com as tarefas concluídas e pendentes, o prazo de entrega e três inconsistências entre o diagrama e o script.

O que foi feito com a resposta: Conferi as inconsistências apontadas e defini a ordem das etapas restantes: diagrama, banco, repositório e aplicação.

Responsável: Vanessa Lonardelli

#### Prompt 009 — Estrutura da aplicação e planejamento do código

Fonte: Claude (Anthropic)

Pedido (resumo): Validação da divisão do código-fonte definida pelo grupo e proposta de estrutura de pastas baseada no projeto de exemplo do professor.

Resposta recebida: Análise das dependências entre as partes (conexão, modelos, controladoras e programa principal), padronização dos nomes das classes e indicação de quais módulos do exemplo reaproveitar (conexion) e quais adaptar (utils, reports, principal.py).

O que foi feito com a resposta: Montei a estrutura src/ no repositório e organizei com o grupo o cronograma e a lista de tarefas de cada integrante.

Responsável: Vanessa Lonardelli

#### Prompt 010 — Classe Fornecedor

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação da classe de modelo do projeto de exemplo para a tabela FORNECEDORES, baseado no exemplo do professor.

Resposta recebida: Classe Fornecedor com atributos, getters, setters e o método to_string.

O que foi feito com a resposta: Revisei a correspondência dos atributos com o script SQL e criei src/model/fornecedores.py.

Responsável: Vanessa Lonardelli

#### Prompt 011 — Controladora de fornecedores

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação da controladora do exemplo para as operações de inserção, atualização e exclusão de fornecedores, baseado no exemplo do professor.

Resposta recebida: Sugestão de controladora com SQL por concatenação, listagem dos registros, seleção por ID, validação de CNPJ, confirmação de exclusão e verificação de FK em EQUIPAMENTOS, com opção de remover os registros filhos.

O que foi feito com a resposta: Revisei o código e criei src/controller/controller_fornecedor.py. Disponibilizei o método busca_fornecedor para uso na controladora de equipamentos. O teste no Oracle será realizado na integração.

Responsável: Vanessa Lonardelli

#### Prompt 012 — Splash screen e menus

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação da tela inicial e dos menus do exemplo para o Sistema de Manutenção de Equipamentos baseados no exemplo do professor.

Resposta recebida: Splash screen com a contagem de registros das três tabelas (select count(1) as total_{tabela} from {tabela}), os integrantes, o professor, a disciplina e o semestre, além dos menus principal, de relatórios e de entidades.

O que foi feito com a resposta: Revisei os arquivos, as informações, fiz ajustes e alinhei os nomes dos relatórios com o grupo.

Responsável: Vanessa Lonardelli

#### Prompt 013 — Bibliotecas Python e conexão com o Oracle

Fonte: Claude (Anthropic)

Pedido (resumo): Diagnóstico das falhas ao instalar as dependências do projeto de exemplo (cx_Oracle==8.3.0 e pandas==1.4.4) e ao conectar a aplicação ao Oracle.

Resposta recebida: Orientação para usar ambiente virtual (venv), conforme o AMBIENTE.txt da VM; explicação de que as versões do exemplo não são compatíveis com o Python 3.12; proposta de troca do cx_Oracle pelo oracledb, biblioteca sucessora mantida pela Oracle; e diagnóstico do erro ORA-01017, causado pela conexão no SID XE em vez do serviço XEPDB1.

O que foi feito com a resposta: Criei o ambiente virtual, atualizei o requirements.txt, ajustei o oracle_queries.py para conectar no XEPDB1 e incluí .venv/ e __pycache__/ no .gitignore. Validei a conexão com uma consulta de contagem.

Responsável: Vanessa Lonardelli

#### Prompt 014 — Testes da controladora de fornecedores no Oracle

Fonte: Claude (Anthropic)

Pedido (resumo): Roteiro para testar a controladora de fornecedores no Oracle sem alterar os dados originais.

Resposta recebida: Sequência de testes com um fornecedor de teste: inserção, CNPJ repetido, atualização parcial, cancelamento da exclusão, bloqueio por FK e exclusão sem dependentes.

O que foi feito com a resposta: Executei os testes, que foram todos aprovados, e removi o fornecedor de teste ao final, mantendo os dados originais.

Responsável: Vanessa Lonardelli

#### Prompt 015 — Configuração da conexão por arquivo .env

Fonte: Claude (Anthropic)

Pedido (resumo): Análise das alterações enviadas pelo grupo ao repositório e configuração da nova forma de conexão, que passou a ler as credenciais de um arquivo .env.

Resposta recebida: Revisão dos arquivos alterados, explicação do funcionamento do .env e do .env.example, discussão sobre manter credenciais fora do repositório e diagnóstico das falhas de login comparando as credenciais sem exibi-las na tela.

O que foi feito com a resposta: Criei o .env local, desfiz uma alteração feita por engano no .env.example antes do commit, evitando expor a senha, corrigi a senha do .env e validei a conexão.

Responsável: Vanessa Lonardelli

#### Prompt 016 — Teste geral do sistema

Fonte: Claude (Anthropic)

Pedido (resumo): Roteiro de teste da aplicação completa, cobrindo os itens de pontuação do edital.

Resposta recebida: Checklist por menu (relatórios, inserir, atualizar e remover), com registros de teste encadeados (fornecedor, equipamento e manutenção) para validar a exclusão em cascata sem afetar os dados originais.

O que foi feito com a resposta: Executei o roteiro completo, com todos os testes aprovados, registrei os resultados no README e removi os registros de teste ao final.

Responsável: Vanessa Lonardelli

#### Prompt 017 — Revisão da estrutura e do README

Fonte: Claude (Anthropic)

Pedido (resumo): Revisão da estrutura do repositório e do README em relação ao edital e ao modelo do grupo.

Resposta recebida: Recomendação de mover as consultas dos relatórios para src/sql/, conforme o esquema do projeto de exemplo, e de completar o README com integrantes, tecnologias, inicialização do Oracle, usuário da conexão e tabela de testes, além da análise de que alterar o retorno ao menu após o bloqueio por FK poderia afetar o comportamento exigido no item 6.c.5 do edital.

O que foi feito com a resposta: Movi os SQLs para src/sql/, ajustei o caminho em relatorios.py, testei os relatórios e atualizei o README, mantendo o fluxo de remoção sem alteração.

Responsável: Vanessa Lonardelli

### Lucas Aguiar

#### Prompt Lucas 001 — Análise inicial e acesso ao repositório

Data: 24/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Análise da estrutura do projeto, dos requisitos da C2 e do acesso ao repositório para iniciar o módulo de manutenções em Python e Oracle.

Resposta recebida: Diagnóstico de falha na autenticação e identificação da necessidade de preparar o acesso ao repositório existente.

O que foi feito com a resposta: A estrutura e as responsabilidades do projeto foram consideradas no planejamento do módulo, sem criação de uma aplicação paralela.

Responsável: Lucas Aguiar

#### Prompt Lucas 002 — Contrato técnico do módulo de manutenções

Data: 25/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Conferência do contrato técnico e dos nomes de tabelas, campos, relacionamentos e interfaces necessários à implementação de manutenções.

Resposta recebida: Orientações para compatibilizar o modelo Manutencao, sua controladora e o relatório JOIN com a estrutura do grupo.

O que foi feito com a resposta: O contrato foi utilizado como referência para os atributos, as associações entre objetos e os limites da implementação.

Responsável: Lucas Aguiar

#### Prompt Lucas 003 — Configuração do ambiente de desenvolvimento

Data: 25/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Orientação para configurar a autenticação SSH da VM com o GitHub, preservando os arquivos existentes e as credenciais privadas.

Resposta recebida: Procedimento de configuração local e teste de autenticação para acesso ao repositório do grupo.

O que foi feito com a resposta: A configuração de acesso foi preparada na VM. Chaves privadas e credenciais permaneceram fora dos arquivos versionados.

Responsável: Lucas Aguiar

#### Prompt Lucas 004 — Clonagem e conferência da branch principal

Data: 25/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Verificação do acesso ao repositório, clonagem na VM e confirmação da branch utilizada pelo grupo.

Resposta recebida: Identificação de main como branch principal do repositório e orientação para desenvolver a contribuição em uma branch própria.

O que foi feito com a resposta: O repositório existente foi clonado e a referência à branch principal foi ajustada para main.

Responsável: Lucas Aguiar

#### Prompt Lucas 005 — Implementação de manutenções e relatório JOIN

Data: 25/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Desenvolvimento do modelo de manutenções, controladora CRUD, consultas com JOIN e testes, respeitando o esquema SQL e os padrões do projeto.

Resposta recebida: Implementação com associação a Equipamento, getters, setters, to_string, validações de data e custo, geração de IDs por sequência e operações no Oracle.

O que foi feito com a resposta: Foram adicionados o modelo, a controladora, o relatório JOIN, as telas de manutenção e os testes na branch lucas/manutencoes-c2. Na versão dessa etapa foram registrados 45 testes aprovados, incluindo 12 no Oracle.

Responsável: Lucas Aguiar

#### Prompt Lucas 006 — Revisão das validações e do tratamento de erros

Data: 26/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Revisão do módulo implementado, da preservação das contribuições existentes e dos casos de erro antes da publicação dos commits.

Resposta recebida: Identificação de falhas no tratamento de conexão encerrada, rollback e valores extremos de custo, após a execução dos testes unitários disponíveis.

O que foi feito com a resposta: Os problemas foram registrados para correção na integração. A revisão dessa etapa executou 33 testes unitários e não modificou o código.

Responsável: Lucas Aguiar

#### Prompt Lucas 007 — Integração das entidades e dos menus

Data: 28/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Integração do módulo de manutenções aos modelos, às controladoras, à conexão Oracle e aos menus existentes, com correção das falhas identificadas.

Resposta recebida: Adaptação de principal.py, dos relatórios e da configuração de conexão; tratamento de erros de Oracle e de valores extremos; preservação dos modelos e menus existentes.

O que foi feito com a resposta: A aplicação passou a utilizar as três entidades e os dois relatórios atuais. As credenciais locais foram retiradas do rastreamento. As alterações foram publicadas na branch de manutenções e posteriormente integradas à main pelo Pull Request #1 em 29/10/2026.

Responsável: Lucas Aguiar

#### Prompt Lucas 008 — Conferência dos requisitos e testes no Oracle

Data: 28/10/2026

Fonte: Codex (OpenAI)

Pedido (resumo): Conferência da aplicação com o edital integral, incluindo SQL textual, menus repetitivos, integridade referencial, relatórios e funcionamento das três entidades.

Resposta recebida: Adequação dos fluxos de inserção, atualização e exclusão, correção dos imports e caminhos SQL e validação por testes unitários e de integração.

O que foi feito com a resposta: Foram registrados 52 testes unitários, 12 testes Oracle de manutenções e 3 testes completos aprovados, com 22 execuções reais do programa na VM. Também foram preparados o guia técnico e o roteiro para demonstrar todos os menus.

Responsável: Lucas Aguiar

#### Prompt Lucas 009 — Documentação de execução no Linux

Data: 29/10/2026

Fonte: ChatGPT Work (OpenAI)

Pedido (resumo): Revisão do README para apresentar instruções gerais de preparação do ambiente Python, configuração local do Oracle e execução do sistema na VM da disciplina.

Resposta recebida: Organização dos comandos, indicação do script real de criação das tabelas e simplificação das informações sobre testes e utilização.

O que foi feito com a resposta: O README foi atualizado na main, com os caminhos dos arquivos conferidos e a formatação verificada na prévia do GitHub. Foram preservados os links do diagrama, do registro de IA e do roteiro de vídeo.

Responsável: Lucas Aguiar

#### Prompt Lucas 010 — Revisão final e padronização da documentação

Data: 29/10/2026

Fonte: ChatGPT Work (OpenAI)

Pedido (resumo): Conferência do código e dos entregáveis em relação ao edital, seguida de padronização dos registros de IA em linguagem técnica e atualização das informações de integração.

Resposta recebida: Levantamento das funcionalidades e entregáveis presentes, dos registros de contribuição e das pendências de entrega; proposta de resumos organizados por pedido, resposta e aplicação.

O que foi feito com a resposta: Na conferência foram executados novamente 52 testes unitários com aprovação; os 15 testes dependentes do Oracle não foram executados nessa sessão. Os registros de Lucas foram organizados em resumos técnicos e as referências documentais ao merge foram atualizadas.

Responsável: Lucas Aguiar

#### Fontes técnicas consultadas

- Edital C2 de Banco de Dados, professor Howard Roatti, atualização de 05/10/2026.
- Script SQL, modelos, controladoras e menus do repositório do grupo.
- Documentação do driver: <https://python-oracledb.readthedocs.io/en/latest/user_guide/sql_execution.html>.
- Autenticação SSH no GitHub: <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints>.
- Oracle XE utilizado nos testes: <https://github.com/gvenzl/oci-oracle-xe>.

### Carlos Henrique Fraga

#### Prompt Carlos 001 — Relatório de custo por equipamento

Data: 28/10/2026

Fonte: ChatGPT (OpenAI)

Pedido (resumo): Apoio na criação da consulta SQL do relatório de custo total de manutenções por equipamento e na adaptação da classe de relatórios (relatorios.py) para ler e executar essa consulta.

Resposta recebida: Consulta com LEFT JOIN entre equipamentos e manutenções, agrupada por equipamento (GROUP BY), com a quantidade de manutenções e o custo total (NVL e SUM), e método na classe Relatorio para exibir o resultado.

O que foi feito com a resposta: Revisei a consulta em relação às tabelas do script SQL, versionei o arquivo sql/relatorio_custo_por_equipamento.sql e adicionei o método get_relatorio_custo_por_equipamento em src/reports/relatorios.py.

Responsável: Carlos Henrique Fraga

#### Prompt Carlos 002 — Conferência do projeto em relação ao edital

Data: 29/10/2026

Fonte: Claude Code (Anthropic)

Pedido (resumo): Leitura do edital em PDF e dos arquivos do repositório, com verificação de cada critério de avaliação e levantamento do que faltava para concluir o trabalho.

Resposta recebida: Checklist dos itens do edital (tabelas, diagrama, script, menus, relatórios com GROUP BY e JOIN, inserção, remoção com verificação de FK, atualização, README, PROMPTS.md e commits) e proposta de implementação das partes que, na cópia local, ainda estavam pendentes.

O que foi feito com a resposta: Ao sincronizar com o GitHub, verificou-se que as partes pendentes já haviam sido implementadas e testadas pelo Lucas. A proposta gerada foi descartada para não sobrescrever o trabalho dos colegas; o commit local de correção do relatório de custo por equipamento foi integrado à branch principal, com o conflito resolvido mantendo a versão do grupo.

Responsável: Carlos Henrique Fraga

#### Prompt Carlos 003 — Revisão final da versão integrada

Data: 29/10/2026

Fonte: Claude Code (Anthropic)

Pedido (resumo): Nova conferência da versão publicada no GitHub em relação ao edital, para confirmar se o trabalho estava pronto para entrega.

Resposta recebida: Confirmação de que o código e a documentação atendem aos itens do edital, execução dos 52 testes unitários com aprovação (15 testes dependentes do Oracle não executados) e lista de pendências fora do código: teste na VM com Oracle, vídeo, inclusão do professor como colaborador e envio do link no AVA.

O que foi feito com a resposta: As pendências foram repassadas ao grupo para conclusão antes do prazo de entrega.

Responsável: Carlos Henrique Fraga

---

## C3 — MongoDB

### Vanessa Lonardelli

#### Prompt 018 — Análise do edital da C3 e planejamento

Fonte: Claude (Anthropic)

Pedido (resumo): Análise do edital da C3 para escolher entre reaproveitar o projeto da C2 ou criar um novo, com levantamento dos requisitos e das etapas.

Resposta recebida: Recomendação de reaproveitar a C2, comparação entre os comandos SQL e os do MongoDB, alerta de que o MongoDB não garante FK nem UNIQUE sozinho e proposta de divisão por integrante, mantendo a da C2.

O que foi feito com a resposta: Adotei o reaproveitamento da C2, mantive a divisão do grupo e assumi também a conexão com o MongoDB, por ser necessária ao script de migração.

Responsável: Vanessa Lonardelli

#### Prompt 019 — Conexão com o MongoDB

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação do módulo de conexão do exemplo do professor para o projeto.

Resposta recebida: Módulo mongo_queries.py com leitura das credenciais pelo .env, uso do banco do projeto e função proximo_id para gerar os IDs, já que o MongoDB não tem sequences.

O que foi feito com a resposta: Revisei e testei a conexão e a geração de IDs no MongoDB, atualizei o .env.example e o requirements.txt (pymongo) e orientei o grupo sobre o uso da função proximo_id.

Responsável: Vanessa Lonardelli

#### Prompt 020 — Script de migração do Oracle para o MongoDB

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação do script createCollectionsAndData.py do exemplo do professor para as tabelas do projeto.

Resposta recebida: Script que cria as coleções com os mesmos nomes das tabelas da C2, copia os registros do Oracle como documentos, mantém as datas como datas e cria índices únicos para IDs, CNPJ e número de série.

O que foi feito com a resposta: Executei a migração e conferi os documentos e a contagem das coleções (3 fornecedores, 4 equipamentos e 5 manutenções), iguais aos da C2.

Responsável: Vanessa Lonardelli

#### Prompt 021 — Controladora de fornecedores

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação da controladora de fornecedores da C2 para os comandos do MongoDB, preservando as alterações feitas pelo grupo.

Resposta recebida: Controladora com insert_one, find, update_one, delete_one, delete_many e count_documents, mantendo as validações, os retornos usados pelo programa principal e a verificação de documentos relacionados antes da exclusão.

O que foi feito com a resposta: Revisei o código e testei no MongoDB a inserção, a atualização, o bloqueio da exclusão e a exclusão sem dependentes, removendo o registro de teste ao final.

Responsável: Vanessa Lonardelli

#### Prompt 022 — Tela inicial e menus

Fonte: Claude (Anthropic)

Pedido (resumo): Adaptação da tela inicial e dos menus para o MongoDB.

Resposta recebida: Contagem com count_documents no lugar do count(1) e troca do termo registros por documentos.

O que foi feito com a resposta: Apliquei as alterações, corrigi um erro de indentação e testei a tela inicial com o banco real.

Responsável: Vanessa Lonardelli

#### Prompt 023 — Testes gerais e revisão final

Fonte: Claude (Anthropic)

Pedido (resumo): Roteiro de teste do sistema completo após a integração das partes do grupo e revisão da estrutura e do README.

Resposta recebida: Checklist por menu com registros de teste encadeados, análise do script alternativo do grupo, identificação de trechos remanescentes do Oracle, sugestões de melhoria na interface e ajustes no README.

O que foi feito com a resposta: Executei o roteiro, com todos os itens aprovados. Restaurei os dados originais com o script de migração após uma exclusão acidental, removi o QUERY_COUNT e o SQL que sobraram, ajustei o README e encaminhei as sugestões de melhoria ao grupo.

Responsável: Vanessa Lonardelli

### Lucas Aguiar

#### Prompt Lucas C3 001 — Migração do módulo de manutenções e integração

Data: 17/11/2026

Fonte: ChatGPT em modo Work (OpenAI)

Pedido (resumo): Adaptar a contribuição de manutenções para MongoDB, integrar o relatório de relacionamentos e o programa principal e verificar o funcionamento, respeitando o escopo dos demais integrantes.

Resposta recebida: Implementação de CRUD nativo MongoDB, conversões de datas e custos, validação da referência a equipamento, relatório com dois `$lookup` e adequação do tratamento de erros. Foram preparados testes automatizados e documentação da C3.

Aplicação da resposta: Código preparado em cópia isolada, com 68 testes aprovados no ambiente de desenvolvimento, incluindo 10 em MongoDB real 7.0.16. Controladoras de fornecedores/equipamentos, conexão, migração, splash e relatório de custo por equipamento preservados. A aplicação na VM MongoDB 4.4 e a publicação dos commits ainda estão pendentes.

Responsável: Lucas Aguiar

#### Prompt Lucas C3 002 — Preparação local sem tentativas de senha

Data: 17/11/2026

Fonte: ChatGPT em modo Work (OpenAI)

Pedido (resumo): Consolidar a preparação do ambiente e eliminar a dependência de tentativas de autenticação no Oracle para iniciar o trabalho da C3.

Resposta recebida: Leitura das tabelas LABDATABASE pelo SQL*Plus do contêiner local com autenticação do sistema operacional, validação dos registros e carga em MongoDB vazio. Instalador com conferência da branch, dos arquivos e backup, limitado aos arquivos da contribuição.

Aplicação da resposta: Procedimento preparado e verificações automatizadas adicionadas. A origem Oracle não recebe comandos de alteração de dados ou de credenciais; bancos MongoDB com documentos são preservados. O acesso real ao Oracle da VM ainda precisa ser executado. O procedimento não publica commits e não comprova, por si só, que a entrega acadêmica está concluída.

Responsável: Lucas Aguiar

#### Complemento — Correção da duração da conexão nos testes

A primeira execução na VM aprovou os 58 testes unitários e falhou nos testes de integração com `Cannot use MongoClient after close`. O objeto MongoQueries era temporário no caminho de configuração local e seu destrutor encerrava o cliente. Foi mantida uma referência ao proprietário durante toda a execução de cada teste. O problema foi reproduzido com autenticação e sem URI alternativa; após a correção, os 68 testes passaram no ambiente MongoDB 7.0.16. A nova versão do instalador aceita os arquivos exatos da versão anterior e preserva outras alterações locais. A nova execução na VM MongoDB 4.4 permanece pendente.

#### Complemento — Conferência do esquema Oracle de origem

Após a correção da duração da conexão, os 68 testes passaram na VM MongoDB 4.4. A leitura Oracle retornou ORA-00904 antes da carga. A consulta fixa a LABDATABASE foi substituída por inspeção do catálogo, verificação das colunas das três tabelas e seleção de esquema compatível, com preferência por origem preenchida. Nenhum esquema ou registro Oracle foi alterado. Foram adicionados seis testes de seleção/exportação, totalizando 74. A nova extração Oracle ainda depende da execução na VM.

#### Prompt Lucas C3 003 — Consolidação da validação

Data: 17/11/2026

Fonte: ChatGPT em modo Work (OpenAI)

Pedido (resumo): Consolidar a configuração local, a preparação da base de demonstração e a validação da contribuição C3.

Aplicação da resposta: Os 74 testes passaram na VM com MongoDB 4.4. Foi criada a origem de demonstração LUCAS_C3_DEMO_75BACDB1 usando o SQL versionado do grupo, e seus dados foram migrados do Oracle para o MongoDB: 3 fornecedores, 4 equipamentos e 5 manutenções. Os dois relatórios foram conferidos no programa: Impressora com 2 manutenções e custo total 430,50; relatório de relacionamentos com os 5 registros esperados. Publicação da contribuição e vídeo permanecem pendentes.

#### Atualização — Conclusão das pendências

As pendências citadas nos registros acima foram concluídas: as alterações foram publicadas na branch main, o sistema foi testado na VM com MongoDB 4.4 pelo grupo, a atualização de manutenções passou a manter o valor atual quando o campo é deixado em branco e o vídeo demonstrativo foi publicado, com o link no README.

Responsável: Lucas Aguiar

