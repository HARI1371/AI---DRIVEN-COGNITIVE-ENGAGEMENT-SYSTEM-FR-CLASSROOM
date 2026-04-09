import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[4]))

import os
import shutil

from project.config import BASE_DIR

def delete_session_files(report_file):

    try:
        if os.path.exists(report_file):
            os.remove(report_file)
            print("Report file deleted.")

    except:
        pass


def clean_temp_folder():

    folder = BASE_DIR / "project/models/counselling/temp"

    if os.path.exists(folder):

        for file in os.listdir(str(folder)):

            path = os.path.join(str(folder), file)

            try:
                os.remove(path)
            except:
                pass


def cleanup_files():
    """Clean up temporary files and temp folder"""
    clean_temp_folder()