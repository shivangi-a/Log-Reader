import os
import json

with open("config.json", "r") as file:
    config = json.load(file)

LOG_FOLDER = config["default_folder"]


def check_all_logs():

    folder_errors = {}

    # Check each immediate subfolder
    for folder in os.listdir(LOG_FOLDER):

        folder_path = os.path.join(LOG_FOLDER, folder)

        if not os.path.isdir(folder_path):
            continue

        error_count = 0

        for root, dirs, files in os.walk(folder_path):

            for file in files:

                if file.endswith(".log") or file.endswith(".txt"):

                    file_path = os.path.join(root, file)

                    try:
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:

                            for line in f:
                                parts = [x.strip() for x in line.split("|", 3)]
                                if len(parts) >= 2:
                                    level = parts[1].upper()

                                    if level == "ERROR":
                                        error_count += 1

                                    


                    except Exception as e:
                        print(e)

        folder_errors[folder] = error_count

    return folder_errors

