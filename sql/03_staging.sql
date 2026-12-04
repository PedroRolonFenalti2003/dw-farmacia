-- Revision 2: alcance 2021-2024; ANIO identifica el anio de cada fila. El filtro West lo aplica Talend.
-- Staging (DWF_STG): sin PK ni indices, PCTFREE 0 NOLOGGING. Se ejecuta conectado como DWF_STG.
-- Longitudes VARCHAR2: maximo medido en data/raw y data/ref (bytes UTF-8) x 1,2, redondeado hacia arriba.

CREATE TABLE STG_PROVIDER_DRUG (
  ANIO                  NUMBER(4),
  PRSCRBR_NPI           NUMBER(10),
  PRSCRBR_LAST_ORG_NAME VARCHAR2(50),   -- max 35
  PRSCRBR_FIRST_NAME    VARCHAR2(30),   -- max 20
  PRSCRBR_CITY          VARCHAR2(40),   -- max 31
  PRSCRBR_STATE_ABRVTN  VARCHAR2(2),
  PRSCRBR_TYPE          VARCHAR2(100),  -- max 74
  BRND_NAME             VARCHAR2(40),   -- max 30
  GNRC_NAME             VARCHAR2(40),   -- max 30
  TOT_CLMS              NUMBER,
  TOT_DAY_SUPLY         NUMBER,
  TOT_DRUG_CST          NUMBER,
  TOT_BENES             NUMBER,
  GE65_TOT_CLMS         NUMBER,
  GE65_TOT_DRUG_CST     NUMBER
) PCTFREE 0 NOLOGGING;

CREATE TABLE STG_PROVIDER (
  ANIO                  NUMBER(4),
  PRSCRBR_NPI           NUMBER(10),
  PRSCRBR_LAST_ORG_NAME VARCHAR2(50),   -- max 35
  PRSCRBR_FIRST_NAME    VARCHAR2(30),   -- max 20
  PRSCRBR_CRDNTLS       VARCHAR2(30),   -- max 20
  PRSCRBR_CITY          VARCHAR2(50),   -- max 40
  PRSCRBR_STATE_ABRVTN  VARCHAR2(2),
  PRSCRBR_RUCA          VARCHAR2(10),   -- max 4
  PRSCRBR_TYPE          VARCHAR2(100),  -- max 74
  TOT_CLMS              NUMBER,
  TOT_DRUG_CST          NUMBER,
  TOT_BENES             NUMBER,
  BRND_TOT_CLMS         NUMBER,
  GNRC_TOT_CLMS         NUMBER,
  OPIOID_TOT_CLMS       NUMBER,
  ANTBTC_TOT_CLMS       NUMBER,
  BENE_AVG_AGE          NUMBER,
  BENE_AVG_RISK_SCRE    NUMBER
) PCTFREE 0 NOLOGGING;

CREATE TABLE STG_GEOGRAPHY_DRUG (
  ANIO                NUMBER(4),
  PRSCRBR_GEO_LVL     VARCHAR2(10),     -- max 8
  PRSCRBR_GEO_CD      VARCHAR2(5),      -- max 2
  PRSCRBR_GEO_DESC    VARCHAR2(50),     -- max 34
  BRND_NAME           VARCHAR2(40),     -- max 30
  GNRC_NAME           VARCHAR2(40),     -- max 30
  TOT_PRSCRBRS        NUMBER,
  TOT_CLMS            NUMBER,
  TOT_DRUG_CST        NUMBER,
  TOT_BENES           NUMBER,
  LIS_BENE_CST_SHR    NUMBER,
  NONLIS_BENE_CST_SHR NUMBER,
  OPIOID_DRUG_FLAG    CHAR(1),
  ANTBTC_DRUG_FLAG    CHAR(1),
  ANTPSYCT_DRUG_FLAG  CHAR(1)
) PCTFREE 0 NOLOGGING;

CREATE TABLE STG_SPENDING_DRUG (
  BRND_NAME    VARCHAR2(40),            -- max 31
  GNRC_NAME    VARCHAR2(40),            -- max 30
  MFTR_NAME    VARCHAR2(20),            -- max 16
  ANIO         NUMBER(4),
  TOT_SPNDNG   NUMBER,
  TOT_DSG_UNTS NUMBER,
  TOT_CLMS     NUMBER,
  TOT_BENES    NUMBER
) PCTFREE 0 NOLOGGING;

CREATE TABLE STG_ESTADO_REGION (
  ESTADO_ABREV  VARCHAR2(5),            -- max 2
  ESTADO_FIPS   VARCHAR2(5),            -- max 2
  ESTADO_NOMBRE VARCHAR2(30),           -- max 24
  DIVISION      VARCHAR2(30),           -- max 18
  REGION        VARCHAR2(20)            -- max 11
) PCTFREE 0 NOLOGGING;

CREATE TABLE STG_ESPECIALIDAD_CATEGORIA (
  ESPECIALIDAD VARCHAR2(100),           -- max 74
  CATEGORIA    VARCHAR2(40)             -- max 30
) PCTFREE 0 NOLOGGING;
