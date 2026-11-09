SELECT
    e.id_equipamento,
    e.nome AS equipamento,
    COUNT(m.id_manutencao) AS quantidade_manutencoes,
    NVL(SUM(m.custo), 0) AS custo_total
FROM equipamentos e
LEFT JOIN manutencoes m
    ON e.id_equipamento = m.id_equipamento
GROUP BY
    e.id_equipamento,
    e.nome
ORDER BY
    e.nome;
