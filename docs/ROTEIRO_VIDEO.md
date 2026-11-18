# Roteiro de gravação — C3 MongoDB

Objetivo: demonstrar o Sistema de Manutenção de Equipamentos e seus menus em MongoDB. Gravar depois de validar a VM. Usar registros fictícios próprios e manter credenciais fora da gravação.

## Sequência

1. Mostrar o splash, integrantes, objetivo e contagens das coleções.
2. Mostrar opção inválida e retorno ao menu.
3. Inserir fornecedor e equipamento de demonstração; anotar os IDs gerados.
4. Inserir duas manutenções desse equipamento com custos 280,50 e 150,00; mostrar a repetição de operações.
5. Abrir custo por equipamento: demonstrar duas manutenções e 430,50 nesse equipamento.
6. Abrir o relatório de manutenções: identificar manutenção, equipamento e fornecedor relacionados por `$lookup`.
7. Atualizar os registros próprios. Para manutenção, preencher todos os campos solicitados e alterar 280,50 para 300,00. Conferir os relatórios: custo total 450,00.
8. Solicitar exclusão e cancelar; mostrar preservação do registro.
9. Solicitar exclusão do equipamento com dependentes e recusar a remoção das manutenções.
10. Excluir somente os registros criados na demonstração: manutenções, equipamento e fornecedor. Mostrar as confirmações.
11. Sair normalmente, com contagens atualizadas.

Explicação sugerida: “O sistema gerencia fornecedores, equipamentos e manutenções. Nesta etapa os dados são armazenados no MongoDB. A aplicação mantém as referências entre as coleções e os relatórios utilizam agregações para apresentar custos e relacionamentos.”

## Publicação

Rever áudio, legibilidade e todos os menus. Publicar no YouTube com acesso permitido ao professor. Coordenar a inclusão do link no README e conferir o acesso ao repositório. Enviar a atividade pelo AVA conforme o prazo e as instruções atuais. A gravação e a publicação ainda estão pendentes.
