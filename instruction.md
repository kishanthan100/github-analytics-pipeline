1. docker-compose up airflow-init

2. docker-compose up -d airflow-webserver airflow-scheduler

3. docker-compose logs -f airflow-


docker-compose exec airflow-scheduler bash
cd /opt/airflow/transform
dbt deps --profiles-dir /opt/airflow/transform


run duckdb
curl https://install.duckdb.org | sh 