"""
Producer DAG.

Responsibilities:

- Export the dataset.
- Validate the dataset.
- Build dataset metadata.
- Trigger the consumer DAG.
"""

from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.standard.operators.trigger_dagrun import (
    TriggerDagRunOperator,
)

from scripts.ingestion.export_images import export_images
from scripts.validation.validate_images import main as validate_dataset

from config import DATASET_URI
import logging

logger = logging.getLogger(__name__)

def build_dataset_metadata(**context):
    """
    Build metadata from the exported dataset.
    """

    ti = context["ti"]

    image_paths = ti.xcom_pull(
        task_ids="export_images"
    )

    if not image_paths:
        raise ValueError(
            "No exported images received."
        )

    metadata = {
        "dataset_uri": DATASET_URI,
    }

    logger.info("Dataset metadata: %s", metadata)

    return metadata


with DAG(
    dag_id="breast_cancer_producer",
    start_date=datetime(2026, 8, 1),
    schedule="35 13 * * *",
    catchup=False,
) as dag:

    export = PythonOperator(
        task_id="export_images",
        python_callable=export_images,
    )

    validate = PythonOperator(
        task_id="validate_dataset",
        python_callable=validate_dataset,
    )

    build_metadata = PythonOperator(
        task_id="build_dataset_metadata",
        python_callable=build_dataset_metadata,
    )

    trigger_consumer = TriggerDagRunOperator(
        task_id="trigger_consumer",
        trigger_dag_id="breast_cancer_consumer_trigger",
        conf={
            "dataset_uri": (
                "{{ ti.xcom_pull("
                "task_ids='build_dataset_metadata'"
                ")['dataset_uri'] }}"
            ),
        },
        wait_for_completion=False,
    )

    export >> validate >> build_metadata >> trigger_consumer