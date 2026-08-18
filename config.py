import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


# Dataset
DATASET_NAME = "emre570/breastcancer-ultrasound-images"

# Directories
DATASET_URI = "/opt/airflow/data/raw"
DEFAULT_DATA_DIR = Path(DATASET_URI)
DEFAULT_OUTPUT_DIR = Path(DATASET_URI)
HF_CACHE_DIR = Path("/opt/airflow/data/huggingface_cache")
DEFAULT_REPORT_PATH = Path(
    "/opt/airflow/data/reports/validation_report.json"
)

# Validation
SUPPORTED_FORMAT = "PNG"
SUPPORTED_MODE = "RGB"

# Export
MAX_WORKERS = 10

# Airflow API
AIRFLOW_API_URL = os.getenv(
    "AIRFLOW_API_URL",
    "http://localhost:8080",
)
AIRFLOW_USERNAME = os.getenv("AIRFLOW_USERNAME")
AIRFLOW_PASSWORD = os.getenv("AIRFLOW_PASSWORD")
AIRFLOW_PRODUCER_DAG_ID = "breast_cancer_producer"