"""
Consume the dataset exported by the producer DAG.
"""

from pathlib import Path


def consume_dataset(dataset_uri: str) -> list[str]:
    """
    Consume the exported dataset.

    Parameters
    dataset_uri : str
        Path to the dataset volume.

    Returns
    list[str]
        Paths of the available images.
    """

    dataset_path = Path(dataset_uri)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset directory not found: {dataset_uri}"
        )

    image_paths = [
        str(path)
        for path in dataset_path.rglob("*.png")
    ]

    print(f"Dataset URI: {dataset_uri}")
    print(f"Images found: {len(image_paths)}")

    if not image_paths:
        raise ValueError(
            "No images found in the dataset."
        )

    print("Dataset consumed successfully.")

    return image_paths