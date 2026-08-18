"""
Consumer DAG using TriggerDagRunOperator.

Responsibilities:

- Receive dataset metadata from the producer DAG.
- Consume the exported dataset.
- Simulate model training.
"""

from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
import logging

from scripts.consumption.consume_dataset import consume_dataset
from scripts.training.train_model import train_model


logger = logging.getLogger(__name__)


def consume_from_producer(**context):
    """
    Receive metadata from the producer and consume the dataset.
    """

    dag_run = context["dag_run"]

    metadata = dag_run.conf

    logger.info("Received metadata from producer: %s", metadata)

    if not metadata:
        raise ValueError(
            "No metadata received from producer DAG."
        )

    dataset_uri = metadata.get("dataset_uri")

    if not dataset_uri:
        raise ValueError(
            "Dataset URI not provided."
        )

    logger.info("Dataset URI: %s", dataset_uri)

    image_paths = consume_dataset(
        dataset_uri=dataset_uri,
    )

    return image_paths


def train_model_task(**context):
    """
    Simulate model training using the consumed dataset.
    """

    ti = context["ti"]

    image_paths = ti.xcom_pull(
        task_ids="consume_dataset"
    )

    if not image_paths:
        raise ValueError(
            "No images received from consume_dataset."
        )

    train_model(
        image_paths=image_paths,
    )


with DAG(
    dag_id="breast_cancer_consumer_trigger",
    start_date=datetime(2026, 8, 1),
    schedule=None,
    catchup=False,
) as dag:

    consume = PythonOperator(
        task_id="consume_dataset",
        python_callable=consume_from_producer,
    )

    train = PythonOperator(
        task_id="train_model",
        python_callable=train_model_task,
    )

    consume >> train