CREATE SEQUENCE seq_fornecedores START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_equipamentos START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_manutencoes  START WITH 1 INCREMENT BY 1 NOCACHE;

CREATE TABLE fornecedores (
    id_fornecedor   INTEGER        NOT NULL,
    nome            VARCHAR2(255)  NOT NULL,
    cnpj            VARCHAR2(14)   NOT NULL,
    telefone        VARCHAR2(20)   NOT NULL,
    email           VARCHAR2(255)  NOT NULL,
    CONSTRAINT pk_fornecedores      PRIMARY KEY (id_fornecedor),
    CONSTRAINT uk_fornecedores_cnpj UNIQUE (cnpj)
);

CREATE TABLE equipamentos (
    id_equipamento  INTEGER        NOT NULL,
    id_fornecedor   INTEGER        NOT NULL,
    nome            VARCHAR2(255)  NOT NULL,
    modelo          VARCHAR2(255)  NOT NULL,
    numero_serie    VARCHAR2(50)   NOT NULL,
    data_aquisicao  DATE           NOT NULL,
    CONSTRAINT pk_equipamentos PRIMARY KEY (id_equipamento),
    CONSTRAINT uk_equipamentos_numero_serie UNIQUE (numero_serie),
    CONSTRAINT fk_equipamentos_fornecedor FOREIGN KEY (id_fornecedor)
        REFERENCES fornecedores (id_fornecedor)
);

CREATE TABLE manutencoes (
    id_manutencao    INTEGER        NOT NULL,
    id_equipamento   INTEGER        NOT NULL,
    data_manutencao  DATE           NOT NULL,
    tipo_manutencao  VARCHAR2(20)   NOT NULL,
    status           VARCHAR2(20)   NOT NULL,
    descricao        VARCHAR2(255)  NOT NULL,
    custo            NUMBER(9,2)    NOT NULL,
    CONSTRAINT pk_manutencoes PRIMARY KEY (id_manutencao),
    CONSTRAINT fk_manutencoes_equipamento FOREIGN KEY (id_equipamento)
        REFERENCES equipamentos (id_equipamento)
);

INSERT INTO fornecedores (id_fornecedor, nome, cnpj, telefone, email)
VALUES (seq_fornecedores.NEXTVAL, 'TechService Ltda', '12345678000190', '2733334444', 'contato@techservice.com.br');
INSERT INTO fornecedores (id_fornecedor, nome, cnpj, telefone, email)
VALUES (seq_fornecedores.NEXTVAL, 'ManutPro Industrial', '98765432000110', '2733335555', 'atendimento@manutpro.com.br');
INSERT INTO fornecedores (id_fornecedor, nome, cnpj, telefone, email)
VALUES (seq_fornecedores.NEXTVAL, 'ClimaFrio Refrigeracao', '45612378000155', '2733336666', 'suporte@climafrio.com.br');

INSERT INTO equipamentos (id_equipamento, id_fornecedor, nome, modelo, numero_serie, data_aquisicao)
VALUES (seq_equipamentos.NEXTVAL, 1, 'Impressora', 'HP LaserJet 400', 'SN-HP-0001', TO_DATE('2024-02-10', 'YYYY-MM-DD'));
INSERT INTO equipamentos (id_equipamento, id_fornecedor, nome, modelo, numero_serie, data_aquisicao)
VALUES (seq_equipamentos.NEXTVAL, 1, 'Notebook', 'Dell Latitude 5420', 'SN-DL-0002', TO_DATE('2023-08-22', 'YYYY-MM-DD'));
INSERT INTO equipamentos (id_equipamento, id_fornecedor, nome, modelo, numero_serie, data_aquisicao)
VALUES (seq_equipamentos.NEXTVAL, 2, 'Compressor', 'Schulz CSL 10', 'SN-SC-0003', TO_DATE('2022-05-05', 'YYYY-MM-DD'));
INSERT INTO equipamentos (id_equipamento, id_fornecedor, nome, modelo, numero_serie, data_aquisicao)
VALUES (seq_equipamentos.NEXTVAL, 3, 'Ar-condicionado', 'Split LG 12000', 'SN-LG-0004', TO_DATE('2024-11-30', 'YYYY-MM-DD'));

INSERT INTO manutencoes (id_manutencao, id_equipamento, data_manutencao, tipo_manutencao, status, descricao, custo)
VALUES (seq_manutencoes.NEXTVAL, 1, TO_DATE('2025-03-15', 'YYYY-MM-DD'), 'Preventiva', 'Concluida', 'Limpeza e troca de toner', 150.00);
INSERT INTO manutencoes (id_manutencao, id_equipamento, data_manutencao, tipo_manutencao, status, descricao, custo)
VALUES (seq_manutencoes.NEXTVAL, 1, TO_DATE('2025-09-20', 'YYYY-MM-DD'), 'Corretiva', 'Concluida', 'Troca do rolo de papel', 280.50);
INSERT INTO manutencoes (id_manutencao, id_equipamento, data_manutencao, tipo_manutencao, status, descricao, custo)
VALUES (seq_manutencoes.NEXTVAL, 2, TO_DATE('2025-06-10', 'YYYY-MM-DD'), 'Corretiva', 'Concluida', 'Troca de bateria', 420.00);
INSERT INTO manutencoes (id_manutencao, id_equipamento, data_manutencao, tipo_manutencao, status, descricao, custo)
VALUES (seq_manutencoes.NEXTVAL, 3, TO_DATE('2025-07-01', 'YYYY-MM-DD'), 'Preventiva', 'Concluida', 'Revisao geral e troca de oleo', 650.00);
INSERT INTO manutencoes (id_manutencao, id_equipamento, data_manutencao, tipo_manutencao, status, descricao, custo)
VALUES (seq_manutencoes.NEXTVAL, 4, TO_DATE('2026-11-05', 'YYYY-MM-DD'), 'Preventiva', 'Agendada', 'Limpeza dos filtros', 0.00);

COMMIT;