"""
Simulate model training using the consumed dataset.
"""

import logging
import time

logger = logging.getLogger(__name__)


def train_model(image_paths: list[str]) -> None:
    """
    Simulate model training using the provided images.

    Parameters
    image_paths : list[str]
        Paths to the images used for training.
    """

    total_images = len(image_paths)

    logger.info(
        "Starting model training."
    )

    logger.info(
        "Training dataset contains %d images.",
        total_images,
    )

    epochs = 3

    for epoch in range(1, epochs + 1):
        logger.info(
            "Epoch %d/%d started.",
            epoch,
            epochs,
        )

        time.sleep(2)

        logger.info(
            "Epoch %d/%d completed.",
            epoch,
            epochs,
        )

    logger.info(
        "Model training simulation completed."
    )