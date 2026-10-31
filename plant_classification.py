import requests
import json
import os
from dotenv import load_dotenv

def get_plantnet_response(image_path):
    # Set up API call
    load_dotenv()
    PLANTNET_API_KEY = os.getenv("PLANTNET_API_KEY")
    PLANTNET_URL = os.getenv("PLANTNET_API_URL")
    PROJECT = "all"
    planetnet_api_endpoint = f"{PLANTNET_URL}/v2/identify/{PROJECT}?api-key={PLANTNET_API_KEY}"

    # Set up image data
    image_data = open(image_path, 'rb')
    files = [('images', (image_path, image_data))]
    data = { 'organs': ['habit'] }

    # Send request
    req = requests.Request('POST', url=planetnet_api_endpoint, files=files, data=data)
    prepared = req.prepare()
    s = requests.Session()
    response = s.send(prepared)
    json_result = json.loads(response.text)

    return json_result