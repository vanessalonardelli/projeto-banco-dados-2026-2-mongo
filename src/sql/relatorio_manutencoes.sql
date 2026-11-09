-- Relatório de Lucas: fornecedor obtido pelo equipamento, conforme as FKs reais.
SELECT
    m.id_manutencao,
    e.id_equipamento,
    e.nome AS equipamento,
    e.modelo,
    e.numero_serie,
    f.id_fornecedor,
    f.nome AS fornecedor,
    m.data_manutencao,
    m.tipo_manutencao,
    m.status,
    m.descricao,
    m.custo
FROM manutencoes m
JOIN equipamentos e ON e.id_equipamento = m.id_equipamento
JOIN fornecedores f ON f.id_fornecedor = e.id_fornecedor
ORDER BY m.data_manutencao, m.id_manutencao;
