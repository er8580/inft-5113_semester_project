import requests
import json
import os
from dotenv import load_dotenv
import util

# Change organ to necessary format
def get_organ(organ):
    return { 'organs': [organ] }

# Removes the API key from text so it is never written to a log file
def hide_key(text, api_key):
    if api_key:
        return str(text).replace(api_key, "<API_KEY>")
    return str(text)

# Sets up + sends API call and returns JSON response
# Raises an Exception with a readable message if anything goes wrong (the GUI shows it to the user)
def get_plantnet_response(image_path, organ):
    # Set up API call
    load_dotenv()
    PLANTNET_API_KEY = os.getenv("PLANTNET_API_KEY")
    PLANTNET_URL = os.getenv("PLANTNET_API_URL")
    PROJECT = "all"
    # rstrip avoids a double slash if the URL in the .env file ends with "/"
    planetnet_api_endpoint = f"{str(PLANTNET_URL).rstrip('/')}/v2/identify/{PROJECT}?api-key={PLANTNET_API_KEY}"

    data = get_organ(organ)

    # Attempt to get response from Pl@ntNet API
    try:
        # "with" closes the image file automatically, even if an error happens
        with open(image_path, 'rb') as image_data:
            # Only send the file name, not the whole path on the user's computer
            files = [('images', (os.path.basename(image_path), image_data))]

            # Send request (timeout stops the app from waiting forever)
            req = requests.Request('POST', url=planetnet_api_endpoint, files=files, data=data)
            prepared = req.prepare()
            with requests.Session() as s:
                response = s.send(prepared, timeout=30)

        # Make sure the response is actually JSON
        try:
            json_result = json.loads(response.text)
        except ValueError:
            raise Exception(f"Pl@ntNet returned a response that could not be read (HTTP status {response.status_code}).")

        # Write to text file in plantnet_responses folder
        util.write_to_file(json_result)

        # Pl@ntNet returns error details as JSON too (e.g. "Species not found"), so check the status code
        if response.status_code != 200:
            reason = json_result.get("message") if isinstance(json_result, dict) else None
            raise Exception(f"Pl@ntNet could not identify this image (HTTP status {response.status_code}"
                            + (f": {reason}" if reason else "") + ").")

        # Make sure there's at least one match so the rest of the app can safely use results[0]
        if not isinstance(json_result, dict) or not json_result.get("results"):
            raise Exception("Pl@ntNet did not return any matches for this image.")

        # Return response
        return json_result

    except requests.exceptions.RequestException as e:

        # Network problems: log the details (without the API key) but show a short message,
        # because the original error text contains the full URL including the API key
        util.write_to_file(f"An error occurred while trying to use the Pl@ntNet model: {hide_key(e, PLANTNET_API_KEY)}")
        raise Exception(f"Could not connect to Pl@ntNet ({type(e).__name__}). Check your internet connection and try again.") from None

    except Exception as e:

        # Write error to file, then pass the error on to the caller
        util.write_to_file(f"An error occurred while trying to use the Pl@ntNet model: {hide_key(e, PLANTNET_API_KEY)}")
        raise