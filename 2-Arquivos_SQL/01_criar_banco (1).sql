-- =====================================================================
-- Modelo físico (MySQL 8) - Coleção de Macrofósseis UFRJ (coleção Piscis)
-- Execute este arquivo inteiro no MySQL Workbench (Ctrl+Shift+Enter).
-- ATENÇÃO: a linha DROP DATABASE apaga o banco anterior com o mesmo nome.
-- =====================================================================
SET NAMES utf8mb4;
DROP DATABASE IF EXISTS fossil_ufrj;
CREATE DATABASE fossil_ufrj CHARACTER SET utf8mb4;
USE fossil_ufrj;

CREATE TABLE contexto_geologico (
    id_contexto      INT           NOT NULL,
    bacia            VARCHAR(100)  NOT NULL,
    unidade          VARCHAR(200)  NOT NULL,
    idade_geologica  VARCHAR(200)  NOT NULL,
    PRIMARY KEY (id_contexto),
    UNIQUE KEY uq_contexto (bacia, unidade, idade_geologica)
);

CREATE TABLE localizacao (
    id_localizacao  INT           NOT NULL,
    pais            VARCHAR(60)   NOT NULL,
    estado          VARCHAR(60)   NOT NULL,
    municipio       VARCHAR(100)  NULL,
    localidade      VARCHAR(200)  NULL,
    PRIMARY KEY (id_localizacao),
    UNIQUE KEY uq_localizacao (pais, estado, municipio, localidade)
);

CREATE TABLE coletor (
    id_coletor     INT           NOT NULL,
    nome_completo  VARCHAR(150)  NOT NULL,
    PRIMARY KEY (id_coletor),
    UNIQUE KEY uq_coletor (nome_completo)
);

CREATE TABLE taxon (
    id_taxon    INT           NOT NULL,
    nome_taxon  VARCHAR(150)  NOT NULL,
    categoria   VARCHAR(40)   NOT NULL,
    PRIMARY KEY (id_taxon),
    UNIQUE KEY uq_taxon (nome_taxon, categoria)
);

CREATE TABLE identificacao_taxonomica (
    id_identificacao        INT           NOT NULL,
    determinador            VARCHAR(150)  NULL,
    ano_determinacao        SMALLINT      NULL,
    situacao_identificacao  VARCHAR(20)   NOT NULL,
    PRIMARY KEY (id_identificacao),
    CONSTRAINT ck_situacao CHECK (situacao_identificacao IN ('Completa', 'Parcial', 'Não identificada'))
);

CREATE TABLE coleta (
    id_coleta                           INT            NOT NULL,
    data_coleta                         DATE           NULL,
    latitude                            DECIMAL(9,6)   NULL,
    longitude                           DECIMAL(9,6)   NULL,
    fk_Localizacao_id_localizacao       INT            NOT NULL,
    fk_Contexto_Geologico_id_contexto   INT            NOT NULL,
    PRIMARY KEY (id_coleta),
    CONSTRAINT fk_coleta_localizacao FOREIGN KEY (fk_Localizacao_id_localizacao)
        REFERENCES localizacao (id_localizacao),
    CONSTRAINT fk_coleta_contexto FOREIGN KEY (fk_Contexto_Geologico_id_contexto)
        REFERENCES contexto_geologico (id_contexto),
    CONSTRAINT ck_latitude  CHECK (latitude  BETWEEN -90  AND 90),
    CONSTRAINT ck_longitude CHECK (longitude BETWEEN -180 AND 180)
);

CREATE TABLE ecomposta (
    fk_Identificacao_Taxonomica_id_identificacao  INT  NOT NULL,
    fk_Taxon_id_taxon                             INT  NOT NULL,
    PRIMARY KEY (fk_Identificacao_Taxonomica_id_identificacao, fk_Taxon_id_taxon),
    CONSTRAINT fk_ecomposta_identificacao FOREIGN KEY (fk_Identificacao_Taxonomica_id_identificacao)
        REFERENCES identificacao_taxonomica (id_identificacao),
    CONSTRAINT fk_ecomposta_taxon FOREIGN KEY (fk_Taxon_id_taxon)
        REFERENCES taxon (id_taxon)
);

CREATE TABLE realiza (
    fk_Coletor_id_coletor  INT  NOT NULL,
    fk_Coleta_id_coleta    INT  NOT NULL,
    PRIMARY KEY (fk_Coletor_id_coletor, fk_Coleta_id_coleta),
    CONSTRAINT fk_realiza_coletor FOREIGN KEY (fk_Coletor_id_coletor)
        REFERENCES coletor (id_coletor),
    CONSTRAINT fk_realiza_coleta FOREIGN KEY (fk_Coleta_id_coleta)
        REFERENCES coleta (id_coleta)
);

CREATE TABLE fossil (
    n_tombamento                                  VARCHAR(30)  NOT NULL,
    n_pecas                                       SMALLINT     NULL,
    n_especimes                                   SMALLINT     NULL,
    estado_conservacao                            VARCHAR(20)  NULL,
    descricao                                     TEXT         NULL,
    observacao                                    TEXT         NULL,
    fk_Identificacao_Taxonomica_id_identificacao  INT          NOT NULL,
    fk_Coleta_id_coleta                           INT          NOT NULL,
    PRIMARY KEY (n_tombamento),
    CONSTRAINT fk_fossil_identificacao FOREIGN KEY (fk_Identificacao_Taxonomica_id_identificacao)
        REFERENCES identificacao_taxonomica (id_identificacao),
    CONSTRAINT fk_fossil_coleta FOREIGN KEY (fk_Coleta_id_coleta)
        REFERENCES coleta (id_coleta),
    CONSTRAINT ck_n_pecas      CHECK (n_pecas >= 0),
    CONSTRAINT ck_n_especimes  CHECK (n_especimes >= 0),
    CONSTRAINT ck_estado       CHECK (estado_conservacao IN ('Bom', 'Regular', 'Ruim'))
);
