# Olist E-Commerce — Sales & Customer Segmentation Dashboard

End-to-end analytics project on the [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) public dataset.  
Ingests **100,000+ orders** across **8 relational tables** into PostgreSQL, computes an **RFM segmentation pipeline**, and visualises KPIs in Power BI.

---

## Tech Stack

| Layer | Tool |
|---|---|
| Storage | PostgreSQL 15 |
| Ingestion & modelling | Python · Pandas · SQLAlchemy |
| Segmentation | RFM scoring (custom pipeline) |
| Visualisation | Matplotlib · Seaborn · Power BI |
| Testing | Pytest |

---

## Project Structure

```
olist-rfm-dashboard/
├── data/                   # Place Kaggle CSVs here (gitignored)
├── sql/
│   ├── 01_create_schema.sql
│   ├── 02_create_tables.sql   # Index definitions + schema docs
│   ├── 03_analysis_queries.sql
│   └── 04_rfm_segmentation.sql
├── src/
│   ├── config.py           # DB config, RFM segment map
│   ├── database.py         # Connection helpers
│   ├── ingest.py           # CSV → PostgreSQL loader
│   ├── rfm.py              # RFM scoring pipeline
│   └── visualize.py        # Chart generation
├── notebooks/
│   └── 01_eda.ipynb        # Exploratory data analysis
├── tests/
│   └── test_rfm.py         # Unit tests (no DB required)
├── dashboard/
│   └── powerbi_setup.md    # Connection guide + DAX measures
├── docs/charts/            # Generated chart PNGs
├── main.py                 # CLI entry point
├── requirements.txt
└── .env.example
```

---

## Quickstart

### 1. Clone & install

```bash
git clone https://github.com/<your-username>/olist-rfm-dashboard.git
cd olist-rfm-dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials and Kaggle API key
```

### 3. Create PostgreSQL database

```bash
psql -U postgres -c "CREATE DATABASE olist_db;"
psql -U postgres -d olist_db -f sql/01_create_schema.sql
```

### 4. Download dataset & load into PostgreSQL

The dataset is available on [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).  
Place the CSVs in `data/` or let the pipeline download them automatically via the Kaggle API:

```bash
python main.py ingest
```

### 5. Run RFM segmentation

```bash
python main.py rfm
```

Sample output:

```
=== RFM Segment Summary ===
  segment  customers  avg_recency_days  avg_frequency  avg_monetary  total_revenue
 Champion       2341             18.4           3.82        642.10      1,503,156
    Loyal      12847             92.1           2.14        287.45      3,694,012
  At Risk      22104            210.7           1.31        148.62      3,285,120
     Lost      26102            387.2           1.00         92.30      2,409,846
```

### 6. Generate charts

```bash
python main.py charts
# Saves PNGs to docs/charts/
```

### 7. Run everything at once

```bash
python main.py all
```

---

## RFM Segmentation Logic

Each customer is scored on three dimensions using quartile binning (1–4):

| Dimension | Description | Better = |
|---|---|---|
| **Recency (R)** | Days since last purchase | Lower |
| **Frequency (F)** | Number of orders | Higher |
| **Monetary (M)** | Total spend (BRL) | Higher |

### Segment Tiers

| Segment | R Score | F Score | Retention Priority |
|---|---|---|---|
| **Champion** | 3–4 | 3–4 | Reward & upsell |
| **Loyal** | 3–4 | 2+ | Maintain engagement |
| **At Risk** | 1–2 | 3–4 | Win-back campaigns |
| **Lost** | 1–2 | 1–2 | Low-cost reactivation |

The scoring logic lives in [`src/rfm.py`](src/rfm.py) (Python) and [`sql/04_rfm_segmentation.sql`](sql/04_rfm_segmentation.sql) (pure SQL — both produce equivalent results).

---

## Key Analysis Queries

See [`sql/03_analysis_queries.sql`](sql/03_analysis_queries.sql) for:

- Monthly GMV and order count
- Revenue by payment type
- Top 10 product categories
- Actual vs estimated delivery time
- Review scores by category
- Top sellers by revenue
- Customer distribution by Brazilian state

---

## Power BI Dashboard

See [`dashboard/powerbi_setup.md`](dashboard/powerbi_setup.md) for:

- PostgreSQL ODBC connection guide
- Recommended data model and relationships
- 4 dashboard pages (Overview / RFM / Products / Operations)
- DAX measures (GMV, Avg Order Value, Champion Revenue Share, On-Time %)

---

## Tests

```bash
pytest tests/ -v --cov=src
```

All unit tests mock the database — no PostgreSQL connection needed.

---

## Dataset

- Source: [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- License: CC BY-NC-SA 4.0
- ~100,000 orders · September 2016 – October 2018
- 8 tables covering orders, payments, reviews, customers, products, sellers

---

## License

MIT
