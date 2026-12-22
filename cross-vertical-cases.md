# Cross-Vertical Corporate Intelligence Recipes (SQL & Python)

Cross-vertical corporate intelligence becomes dramatically more actionable when you join official business registries against insolvency notices, non-residential building permits, public contracts, job postings, and international sanctions lists using exact official corporate identifiers (`CompanyNumber`, `SIREN`, `NIT`).

Every example below is extracted directly from **`cruces_verticales.sqlite`** (17,336 signals across 24 countries, 495 legal entities present in 3+ verticals, strict **0/0/0** quality: 0 empty fields, 0 private personal data, legal entities only).

Live interactive reference: [Alertadata Cross-Vertical Use Cases](https://alertadata.com/cases?ref=github_casos)

---

## Case 1 — United Kingdom: Companies House × The Gazette Corporate Insolvencies × Jobs

**Business problem:** Credit, procurement, and supply-chain teams often discover a supplier insolvency weeks too late—sometimes while Companies House still shows the entity as `Active` or while the employer still has live job openings. Matching The Gazette insolvency notices by exact UK `CompanyNumber` (`GB_CH:<number>`) surfaces immediate supplier risk alerts (1,373 exact UK insolvency signals).

### Verified live sample

| Official ID | Company | Notice Date | Cross-Vertical Signal |
|---|---|---|---|
| `GB_CH:04115820` | **UNILABS LIMITED** | 2026-08-07 | Appointment of Administrators (estado registral: In Administration; contratos: 0; ofertas empleo: 1) |
| `GB_CH:00253240` | **NATIONAL CAR PARKS LIMITED** | 2026-05-06 | Meetings of Creditors (estado registral: In Administration; contratos: 0; ofertas empleo: 3) |
| `GB_CH:02917765` | **NOVASTRUCT UK LIMITED** | 2026-12-22 | Appointment of Administrators (estado registral: Active; contratos: 0; ofertas empleo: 0) |
| `GB_CH:SC090662` | **NORSCOT JOINERY LIMITED** | 2026-12-22 | Appointment of Administrators (estado registral: In Administration; contratos: 0; ofertas empleo: 0) |

### Copy-paste SQL (`cruces_verticales.sqlite`)

```sql
SELECT
  identificador_oficial AS company_number,
  entidad_cruzada       AS company_name,
  fecha_evento_riesgo   AS notice_date,
  verticales_afectados  AS verticals,
  detalle_riesgo        AS insolvency_detail,
  url_riesgo            AS gazette_notice_url
FROM senales_riesgo_cumplimiento
WHERE pais = 'GB'
  AND fuente_riesgo = 'uk_gazette_insolvencias'
  AND tipo_coincidencia = 'identificador_oficial'
ORDER BY fecha_evento_riesgo DESC
LIMIT 20;
```

### Copy-paste Python

```python
import sqlite3, json

conn = sqlite3.connect("cruces_verticales.sqlite")
conn.row_factory = sqlite3.Row
rows = conn.execute("""
    SELECT identificador_oficial, entidad_cruzada, fecha_evento_riesgo,
           verticales_afectados, detalle_riesgo, url_riesgo
    FROM senales_riesgo_cumplimiento
    WHERE pais = 'GB' AND fuente_riesgo = 'uk_gazette_insolvencias'
    ORDER BY fecha_evento_riesgo DESC LIMIT 10
""").fetchall()
print(json.dumps([dict(r) for r in rows], indent=2))
```

Need automated UK insolvency and supplier risk feeds? [Request access on Alertadata Enterprise](https://alertadata.com/enterprise?ref=github_caso_uk_insolvencias).

---

## Case 2 — France: INSEE Sirene × Sitadel2 Corporate Building Permits × Tenders × Jobs

**Business problem:** B2B sales teams in engineering, construction, materials, HVAC, and industrial services want accounts with active capital projects right now. Joining France Sitadel2 non-residential building permits (`PC`, `DP`) with INSEE Sirene (`FR_SIREN:<9-digit>`), public contract awards, and active hiring highlights expanding legal entities across up to 4 verticals (7,107 France permit signals).

### Verified live sample

| Official ID | Company | Region | Permits (Sitadel2) | Tenders & Hiring |
|---|---|---|---|---|
| `FR_SIREN:444523526` | **ARTELIA SAS** | Nouvelle-Aquitaine | 5 (DP; PC) · 2026-09-29 | 4 contracts · 339 jobs |
| `FR_SIREN:477181010` | **API RESTAURATION** | Bourgogne-Franche-Comté | 2 (DP; PC) · 2025-12-05 | 7 contracts · 124 jobs |
| `FR_SIREN:305405045` | **AFTRAL** | Normandie | 22 (DP; PC) · 2026-05-25 | 0 contracts · 174 jobs |
| `FR_SIREN:777380783` | **HOSPITALITE SAINT THOMAS DE VILLENEUVE** | Bretagne | 5 (DP; PC) · 2026-02-08 | 0 contracts · 115 jobs |

### Copy-paste SQL (`cruces_verticales.sqlite`)

```sql
SELECT
  m.empresa_nombre,
  m.n_verticales,
  m.n_contratos,
  m.n_ofertas_empleo,
  lo.n_licencias_obra,
  lo.tipos_licencia_obra,
  lo.region,
  lo.fecha_ultima_licencia,
  lo.detalle_cruce
FROM senales_multivertical_3plus m
JOIN senales_licencias_obra lo
  ON lo.pais = 'FR'
 AND lo.denominacion_normalizada = m.denominacion_normalizada
WHERE m.pais = 'FR'
  AND CAST(lo.n_licencias_obra AS INTEGER) > 0
ORDER BY CAST(m.n_verticales AS INTEGER) DESC,
         CAST(lo.n_licencias_obra AS INTEGER) DESC
LIMIT 20;
```

### Copy-paste Python

```python
import sqlite3, json

conn = sqlite3.connect("cruces_verticales.sqlite")
conn.row_factory = sqlite3.Row
rows = conn.execute("""
    SELECT m.empresa_nombre, m.n_verticales, m.n_contratos,
           m.n_ofertas_empleo, lo.n_licencias_obra, lo.region, lo.detalle_cruce
    FROM senales_multivertical_3plus m
    JOIN senales_licencias_obra lo
      ON lo.pais = 'FR' AND lo.denominacion_normalizada = m.denominacion_normalizada
    WHERE m.pais = 'FR'
    ORDER BY CAST(m.n_verticales AS INTEGER) DESC LIMIT 10
""").fetchall()
print(json.dumps([dict(r) for r in rows], indent=2, ensure_ascii=False))
```

Want daily France Sirene + Sitadel2 B2B expansion feeds? [Request access on Alertadata Enterprise](https://alertadata.com/enterprise?ref=github_caso_fr_sitadel2).

---

## Case 3 — International Risk & Compliance: EU / UK / US OFAC Sanctions × Official Business Registries

**Business problem:** Compliance and onboarding teams need automated screening of corporate counterparties against official public sanctions lists before signing contracts or processing invoices. Alertadata strictly cross-matches legal entities from EU Financial Sanctions (16), UK FCDO Sanctions (39), and US OFAC SDN (232) against official business registries (287 strict matches).

> **Due diligence notice:** All rows originate exclusively from official public sanctions lists (EU Financial Sanctions, UK FCDO, US OFAC) and official public business registries, filtered strictly to **legal entities only** (zero private individuals). These matches are pre-screening due-diligence signals; always verify against the primary official gazette before making legal or financial decisions.

### Verified live sample

| Sanctions List | Registry ID | Listed Legal Entity | Registry Entity | Regime & List ID |
|---|---|---|---|---|
| EU Financial Sanctions | `GB_CH:05899996` | **BRIGHTMILE LIMITED** | BRIGHTMILE LIMITED | ID lista: EU.14117.54 | Programa/Régimen: UKR | Estado UK CH: Active |
| EU Financial Sanctions | `FR_SIREN:712003771` | **Bank Melli Iran** | BANK MELLI IRAN | ID lista: EU.13719.21 | Programa/Régimen: IRN | Estado SIRENE: Activa |
| UK FCDO Sanctions | `GB_CH:NI051689` | **NORTHERN ENGINEERING LIMITED LIABILITY COMPANY** | NORTHERN ENGINEERING LTD | ID lista: RUS3701 | Programa/Régimen: The Russia (Sanctions) (EU Exit) Regulations 2019 | Estado UK CH: Active |
| UK FCDO Sanctions | `GB_CH:16141366` | **PILOT FINANCE LIMITED** | PILOT FINANCE LTD | ID lista: RUS3660 | Programa/Régimen: The Russia (Sanctions) (EU Exit) Regulations 2019 | Estado UK CH: Active |
| US OFAC SDN | `CO_NIT:902099723` | **INVERSIONES GANAGRO LTDA.** | INVERSIONES GANAGRO SAS | ID lista: OFAC-11856 | Programa/Régimen: SDNTK |
| US OFAC SDN | `FR_SIREN:913251138` | **3K GROUP LIMITED** | 3K GROUP | ID lista: OFAC-50923 | Programa/Régimen: RUSSIA-EO14024 | Estado SIRENE: Activa |

### Copy-paste SQL (`cruces_verticales.sqlite`)

```sql
SELECT
  fuente_riesgo         AS sanctions_list,
  identificador_oficial AS registry_id,
  entidad_riesgo        AS sanctioned_legal_entity,
  entidad_cruzada       AS registry_match,
  fecha_evento_riesgo   AS list_date,
  detalle_riesgo        AS regime_detail
FROM senales_riesgo_cumplimiento
WHERE tipo_riesgo = 'sancion_internacional'
  AND fuente_riesgo IN (
    'eu_sanciones_entidades',
    'uk_sanciones_entidades',
    'us_ofac_entidades'
  )
ORDER BY fecha_evento_riesgo DESC
LIMIT 25;
```

### Copy-paste Python

```python
import sqlite3, json

conn = sqlite3.connect("cruces_verticales.sqlite")
conn.row_factory = sqlite3.Row
rows = conn.execute("""
    SELECT fuente_riesgo, identificador_oficial, entidad_riesgo,
           entidad_cruzada, detalle_riesgo, fecha_evento_riesgo
    FROM senales_riesgo_cumplimiento
    WHERE tipo_riesgo = 'sancion_internacional'
    ORDER BY fecha_evento_riesgo DESC LIMIT 15
""").fetchall()
print(json.dumps([dict(r) for r in rows], indent=2, ensure_ascii=False))
```

Need automated sanctions and corporate registry compliance feeds? [Request access on Alertadata Enterprise](https://alertadata.com/enterprise?ref=github_caso_cumplimiento_sanciones).
