from datetime import datetime

import requests

from config import (
    AIRFLOW_API_URL,
    AIRFLOW_USERNAME,
    AIRFLOW_PASSWORD,
    AIRFLOW_PRODUCER_DAG_ID,
)


def get_access_token() -> str:
    """Authenticate with Airflow and return an access token."""

    if not AIRFLOW_USERNAME or not AIRFLOW_PASSWORD:
        raise ValueError(
            "AIRFLOW_USERNAME and AIRFLOW_PASSWORD "
            "must be configured."
        )

    response = requests.post(
        f"{AIRFLOW_API_URL}/auth/token",
        json={
            "username": AIRFLOW_USERNAME,
            "password": AIRFLOW_PASSWORD,
        },
        timeout=30,
    )

    response.raise_for_status()

    return response.json()["access_token"]


def trigger_producer(token: str) -> None:
    """Trigger the producer DAG through the Airflow REST API."""

    url = (
        f"{AIRFLOW_API_URL}/api/v2/dags/"
        f"{AIRFLOW_PRODUCER_DAG_ID}/dagRuns"
    )

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "logical_date": datetime.now().astimezone().isoformat(),
        },
        timeout=30,
    )

    response.raise_for_status()

    print("Producer DAG triggered successfully.")
    print(response.json())


if __name__ == "__main__":
    token = get_access_token()

    print("Authentication successful.")

    trigger_producer(token)