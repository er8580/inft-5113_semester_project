import os
import sys
from datetime import datetime
import json

# Handles writing JSON response from Pl@ntNet (or an error message) to a text file
# File naming feature AI-generated; see report for more details
# Logging is a "nice to have", so this function never raises: if the file can't be
# written, it prints a note to the console and returns False instead of crashing the app.
def write_to_file(text):
    try:
        # Microseconds are included so two files saved in the same second never overwrite each other
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"full_plantnet_response_{timestamp}.txt"

        folder_path = 'plantnet_responses'
        file_path = os.path.join(folder_path, filename)

        # exist_ok avoids an error if the folder appears between the check and the creation
        os.makedirs(folder_path, exist_ok=True)

        # Dictionaries and lists are written as formatted JSON; anything else is written as text
        if isinstance(text, (dict, list)):
            text = json.dumps(text, indent=4, ensure_ascii=False)
        else:
            text = str(text)

        # utf-8 so plant names / messages with accents or symbols don't fail on Windows
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(text)

        return True

    except Exception as e:
        print(f"Something went wrong when writing to file: {e}", file=sys.stderr)
        return False