"""
Export images from a Hugging Face dataset to the local data volume.

Responsibilities:
- Download/load the dataset from Hugging Face.
- Create the directory structure.
- Save images by split and class.
- Return exported image paths for XCom.
"""

import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from datasets import load_dataset
from config import (
    DATASET_NAME,
    DEFAULT_OUTPUT_DIR,
    HF_CACHE_DIR,
    MAX_WORKERS,
)


logger = logging.getLogger(__name__)





def create_directory_structure(
    output_dir: Path,
    splits,
    classes,
) -> None:
    """
    Create the dataset directory structure.
    """

    for split in splits:
        for class_name in classes:
            (
                output_dir / split / class_name
            ).mkdir(
                parents=True,
                exist_ok=True,
            )


def save_image(
    image,
    image_path: Path,
) -> str:
    """
    Save a single image to disk.
    """

    if not image_path.exists():
        image.save(image_path)

    return image_path.as_posix()


def export_images(
    output_dir: str = str(DEFAULT_OUTPUT_DIR),
) -> list[str]:
    """
    Load the Hugging Face dataset and export images locally.
    """

    logger.info(
        "Loading dataset: %s",
        DATASET_NAME,
    )

    dataset = load_dataset(
        DATASET_NAME,
        cache_dir=str(HF_CACHE_DIR),
    )

    output_dir = Path(output_dir)

    classes = dataset["train"].features["label"].names
    splits = list(dataset.keys())

    create_directory_structure(
        output_dir,
        splits,
        classes,
    )

    image_paths = []

    for split in splits:

        split_size = len(dataset[split])

        logger.info(
            "Starting split: %s (%d images)",
            split,
            split_size,
        )

        tasks = []

        for idx, sample in enumerate(dataset[split]):

            image = sample["image"]
            label_id = sample["label"]

            class_name = classes[label_id]

            filename = (
                f"{split}_{class_name}_{idx:04d}.png"
            )

            image_path = (
                output_dir
                / split
                / class_name
                / filename
            )

            tasks.append(
                (image, image_path)
            )

        with ThreadPoolExecutor(
            max_workers=MAX_WORKERS
        ) as executor:

            split_paths = list(
                executor.map(
                    lambda task: save_image(
                        task[0],
                        task[1],
                    ),
                    tasks,
                )
            )

        image_paths.extend(split_paths)

        logger.info(
            "Completed split: %s (%d/%d images)",
            split,
            len(split_paths),
            split_size,
        )

    logger.info(
        "Total images exported: %d",
        len(image_paths),
    )

    return image_paths