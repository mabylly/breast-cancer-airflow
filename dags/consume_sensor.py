from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.standard.sensors.external_task import ExternalTaskSensor

from scripts.consumption.consume_dataset import consume_dataset
from scripts.training.train_model import train_model
import logging
from config import DATASET_URI

logger = logging.getLogger(__name__)

def consume_dataset_from_sensor():
    """
    Consume the dataset exported by the producer.
    """

    logger.info("Producer DAG finished.")
    logger.info("Dataset URI: %s", DATASET_URI)

    image_paths = consume_dataset(
        dataset_uri=DATASET_URI,
    )

    logger.info(
        "Dataset consumed. Images available: %d",
        len(image_paths),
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

    logger.info(
        "Starting training with %d images.",
        len(image_paths),
    )

    train_model(
        image_paths=image_paths,
    )


with DAG(
    dag_id="breast_cancer_consumer_sensor",
    start_date=datetime(2026, 8, 1),
    schedule="38 13 * * *",
    catchup=False,
) as dag:

    wait_for_producer = ExternalTaskSensor(
        task_id="wait_for_producer",
        external_dag_id="breast_cancer_producer",
        external_task_id=None,
        allowed_states=["success"],
        failed_states=["failed"],
        execution_delta=timedelta(minutes=3),
        mode="reschedule",
        poke_interval=10,
        timeout=300,
    )

    consume = PythonOperator(
        task_id="consume_dataset",
        python_callable=consume_dataset_from_sensor,
    )

    train = PythonOperator(
        task_id="train_model",
        python_callable=train_model_task,
    )

    wait_for_producer >> consume >> train
