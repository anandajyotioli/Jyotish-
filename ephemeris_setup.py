"""
Nepali Jyotish
Swiss Ephemeris Data Setup

Purpose:
- Read Swiss Ephemeris data directly from ZIP.
- Extract required .se1 files safely.
- Configure Swiss Ephemeris data directory.
- Use Lahiri Ayanamsha.
"""

import os
import zipfile
import tempfile
from pathlib import Path

import swisseph as swe


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# ZIP file uploaded to GitHub repository root
ZIP_PATH = BASE_DIR / "nepali_jyotish_ephe_1900_2100.zip"

# Destination directory
EPHE_DIR = BASE_DIR / "ephe"

# Required Swiss Ephemeris files
REQUIRED_FILES = [
    "ephe/sepl_18.se1",
    "ephe/semo_18.se1",
]


def extract_ephemeris_files():

    if not ZIP_PATH.exists():
        raise FileNotFoundError(
            f"Ephemeris ZIP not found: {ZIP_PATH.name}"
        )

    EPHE_DIR.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as archive:

            # Check ZIP integrity
            bad_file = archive.testzip()

            if bad_file is not None:
                raise RuntimeError(
                    f"ZIP integrity error: {bad_file}"
                )

            available_files = archive.namelist()

            for member in REQUIRED_FILES:

                if member not in available_files:
                    raise FileNotFoundError(
                        f"Required file missing in ZIP: {member}"
                    )

                file_info = archive.getinfo(member)

                if file_info.file_size <= 0:
                    raise RuntimeError(
                        f"Invalid empty file: {member}"
                    )

                filename = Path(member).name
                destination = EPHE_DIR / filename

                # Extract safely using a temporary file
                data = archive.read(member)

                with tempfile.NamedTemporaryFile(
                    dir=EPHE_DIR,
                    delete=False
                ) as temporary:

                    temporary.write(data)
                    temporary_path = Path(temporary.name)

                os.replace(temporary_path, destination)

                if not destination.exists():
                    raise RuntimeError(
                        f"Extraction failed: {filename}"
                    )

                if destination.stat().st_size != file_info.file_size:
                    raise RuntimeError(
                        f"File size mismatch: {filename}"
                    )

    except zipfile.BadZipFile as error:
        raise RuntimeError(
            "Invalid Ephemeris ZIP archive."
        ) from error

    return True


def configure_ephemeris():

    # Extract required data files
    extract_ephemeris_files()

    # Configure Swiss Ephemeris data directory
    swe.set_ephe_path(str(EPHE_DIR))

    # Configure Lahiri Ayanamsha
    swe.set_sid_mode(swe.SIDM_LAHIRI)

    # Verify required files
    for filename in ["sepl_18.se1", "semo_18.se1"]:

        filepath = EPHE_DIR / filename

        if not filepath.exists():
            raise RuntimeError(
                f"Ephemeris data unavailable: {filename}"
            )

    return {
        "status": "success",
        "engine": "Swiss Ephemeris",
        "ayanamsha": "Lahiri",
        "data_directory": str(EPHE_DIR),
        "files": [
            "sepl_18.se1",
            "semo_18.se1"
        ]
    }
