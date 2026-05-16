from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import sys

sys.path.insert(0, '/opt/airflow/extract')
sys.path.insert(0, '/opt/airflow/load')

from fetch_github import fetch_all
from load_to_duckdb import load_all
from export_serving import export_serving

default_args = {
    'owner': 'airflow',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='github_analytics_pipeline',
    default_args=default_args,
    description='ELT pipeline for GitHub analytics',
    schedule_interval='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['github', 'elt', 'duckdb'],
) as dag:

    extract = PythonOperator(
        task_id='extract_github',
        python_callable=fetch_all,
    )

    load = PythonOperator(
        task_id='load_to_duckdb',
        python_callable=load_all,
    )

    dbt_staging = BashOperator(
        task_id='dbt_staging',
        bash_command='cd /opt/airflow/transform && dbt run --select staging --profiles-dir /opt/airflow/transform',
    )

    dbt_marts = BashOperator(
        task_id='dbt_marts',
        bash_command='cd /opt/airflow/transform && dbt run --select marts --profiles-dir /opt/airflow/transform',
    )

    export = PythonOperator(
    task_id='export_serving_db',
    python_callable=export_serving,
)


    extract >> load >> dbt_staging >> dbt_marts >> export




    


# from airflow import DAG
# from airflow.operators.python import PythonOperator
# from datetime import datetime, timedelta

# default_args = {
#     'owner': 'airflow',
#     'retries': 1,
#     'retry_delay': timedelta(minutes=5),
# }

# def say_hello():
#     print("hi — DAG is working!")

# with DAG(
#     dag_id='github_analytics_pipeline',
#     default_args=default_args,
#     description='ELT pipeline for GitHub analytics',
#     schedule_interval='@daily',
#     start_date=datetime(2024, 1, 1),
#     catchup=False,
#     tags=['github', 'elt', 'duckdb'],
# ) as dag:

#     test = PythonOperator(
#         task_id='test',
#         python_callable=say_hello,
#     )