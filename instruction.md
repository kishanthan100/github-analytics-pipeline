To init the airflow
1. docker-compose up airflow-init

To run the airflow webserver and schedular
2. docker-compose up -d airflow-webserver airflow-scheduler

To see the logs
3. docker-compose logs -f airflow-

To manually initiate,run, deps the process inside the container
docker-compose exec airflow-scheduler bash
cd /opt/airflow/transform
dbt deps --profiles-dir /opt/airflow/transform


To chech the data in the duckedb i n local
run duckdb
curl https://install.duckdb.org | sh 