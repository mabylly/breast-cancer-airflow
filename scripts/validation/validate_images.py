"""
Dataset validation module.

Responsibilities:
- Validate exported images.
- Detect corrupted or empty files.
- Detect duplicate images.
- Calculate class distribution.
- Generate a validation report.
"""

from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from collections import defaultdict
from PIL import Image

import hashlib
import json
import logging

from config import (
    DEFAULT_DATA_DIR,
    DEFAULT_REPORT_PATH,
    SUPPORTED_FORMAT,
    SUPPORTED_MODE,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def validate_single_image(image_path: Path) -> Dict[str, Any]:
    """
    Validate a single image.

    Parameters
    image_path : Path
        Path to the image.

    Returns
    Dict[str, Any]
        Validation result.
    """

    result = {
        "image_path": image_path.as_posix(),
        "valid": True,
        "error": None,
        "width": None,
        "height": None,
        "mode": None,
        "format": None,
        "sha256": None,
    }

    try:

        if not image_path.exists():
            raise FileNotFoundError("File not found.")

        if image_path.stat().st_size == 0:
            raise ValueError("Empty file.")

        sha256 = hashlib.sha256()

        with open(image_path, "rb") as file:
            sha256.update(file.read())

        result["sha256"] = sha256.hexdigest()

        # Verify integrity
        with Image.open(image_path) as img:
            img.verify()

        # Reopen image after verify()
        with Image.open(image_path) as img:

            result["width"] = img.width
            result["height"] = img.height
            result["mode"] = img.mode
            result["format"] = img.format

            if img.width <= 0 or img.height <= 0:
                raise ValueError("Invalid image dimensions.")

            if img.mode != SUPPORTED_MODE:
                raise ValueError(
                    f"Expected {SUPPORTED_MODE}, found {img.mode}."
                )

            if img.format != SUPPORTED_FORMAT:
                raise ValueError(
                    f"Expected {SUPPORTED_FORMAT}, found {img.format}."
                )

    except Exception as error:

        result["valid"] = False
        result["error"] = str(error)

    return result


def validate_images(
    data_dir: Path = DEFAULT_DATA_DIR,
) -> Dict[str, Any]:
    """
    Validate all images.

    Parameters
    data_dir : Path
        Dataset directory.

    Returns
    Dict[str, Any]
        Validation results.
    """

    if not data_dir.exists():
        raise FileNotFoundError(
            f"Directory not found: {data_dir}"
        )

    logger.info("Starting dataset validation...")
    logger.info("Dataset directory: %s", data_dir)

    image_paths = sorted(data_dir.rglob("*.png"))

    logger.info("Images found: %d", len(image_paths))

    results = []

    total_images = 0
    valid_images = 0
    invalid_images = 0

    for image_path in image_paths:

        total_images += 1

        result = validate_single_image(image_path)

        results.append(result)

        if result["valid"]:
            valid_images += 1
        else:
            invalid_images += 1

    logger.info("Image validation completed.")

    return {
        "execution_time": datetime.now().isoformat(),
        "dataset_directory": data_dir.as_posix(),
        "total_images": total_images,
        "valid_images": valid_images,
        "invalid_images": invalid_images,
        "details": results,
    }
def detect_duplicates(
    details: list[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Detect duplicate images using SHA-256 hashes.

    Parameters
    details : list[Dict[str, Any]]
        Image validation results.

    Returns
    Dict[str, Any]
        Duplicate information.
    """

    logger.info("Detecting duplicate images...")

    hash_map = defaultdict(list)

    for image in details:

        if not image["valid"]:
            continue

        hash_map[image["sha256"]].append(
            image["image_path"]
        )

    duplicate_groups = []
    duplicate_images = 0

    for sha256, images in hash_map.items():

        if len(images) > 1:

            duplicate_groups.append(
                {
                    "sha256": sha256,
                    "images": images,
                }
            )

            duplicate_images += len(images)

    logger.info(
        "Duplicate groups found: %d",
        len(duplicate_groups),
    )

    return {
        "duplicate_groups": len(duplicate_groups),
        "duplicate_images": duplicate_images,
        "files": duplicate_groups,
    }


def calculate_class_distribution(
    details: list[Dict[str, Any]],
) -> Dict[str, Dict[str, int]]:
    """
    Calculate the number of images per class.

    Parameters
    details : list[Dict[str, Any]]
        Image validation results.

    Returns
    Dict[str, Dict[str, int]]
        Distribution by split and class.
    """

    logger.info("Calculating class distribution...")

    distribution = defaultdict(
        lambda: defaultdict(int)
    )

    for image in details:

        if not image["valid"]:
            continue

        path = Path(image["image_path"])

        # data/raw/train/benign/image.png
        split = path.parts[-3]
        class_name = path.parts[-2]

        distribution[split][class_name] += 1

    logger.info("Class distribution calculated.")

    return {
        split: dict(classes)
        for split, classes in distribution.items()
    }


def build_report(
    validation: Dict[str, Any],
    duplicates: Dict[str, Any],
    class_distribution: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build the final validation report.

    Parameters
    validation : Dict[str, Any]

    duplicates : Dict[str, Any]

    class_distribution : Dict[str, Any]

    Returns
    Dict[str, Any]
        Final report.
    """

    return {

        "summary": {

            "execution_time": validation["execution_time"],

            "dataset_directory": validation["dataset_directory"],

            "supported_format": SUPPORTED_FORMAT,

            "supported_mode": SUPPORTED_MODE,

            "total_images": validation["total_images"],

            "valid_images": validation["valid_images"],

            "invalid_images": validation["invalid_images"],

        },

        "duplicates": duplicates,

        "class_distribution": class_distribution,

        "details": validation["details"],

    }

def save_report(
    report: Dict[str, Any],
    output_path: Path = DEFAULT_REPORT_PATH,
) -> None:
    """
    Save validation report.

    Parameters
    report : Dict[str, Any]
        Validation report.

    output_path : Path
        Output JSON path.
    """

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    logger.info(
        "Validation report saved to %s",
        output_path,
    )


def main() -> None:
    """
    Execute the dataset validation pipeline.
    """

    validation = validate_images()

    duplicates = detect_duplicates(
        validation["details"]
    )

    class_distribution = calculate_class_distribution(
        validation["details"]
    )

    report = build_report(
        validation,
        duplicates,
        class_distribution,
    )

    save_report(report)

    logger.info("Dataset validation completed successfully.")


if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        logger.exception(
            "Dataset validation failed: %s",
            error,
        )

        raise