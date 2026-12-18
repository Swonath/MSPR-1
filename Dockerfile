# Image Airflow du projet : image officielle + les paquets de requirements-airflow.txt
FROM apache/airflow:3.4.1

COPY requirements-airflow.txt /requirements-airflow.txt
RUN pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" -r /requirements-airflow.txt
