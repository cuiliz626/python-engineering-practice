# Python End-to-End Data Engineering ETL Pipeline

A repository for local end-to-end practice, build according to modern Python data engineering standards

## Core Features and Tech Stack
* **Environment and Engineering Standards**: Uses 'venv' for virtual environment isolation, 'pathlib' for cross-platform path management, comprehensive type hints, and a modular design.
* **Data Extraction(Extract)**: Leverage 'request' combine with 'urllib3.Retry' to fetch data from the UK open data API ('data.ploice.uk'), featuring exponential backoff retries and timeout controls.
* **Data Transfoirmation(Transform)**: Employs 'pandas.json_normalize()' to flatten deeply nested JSON structures, handling field mapping, default values for nulls, type conversion, and deduplication.
* **Data Lake Storage(Load)**: Utilizes 'pyarrow' to write processed data into 'Parquet' files-- a columnar shortage format--compressed using 'Snappy'
