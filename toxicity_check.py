import json
from google import genai

def get_toxicity_response(json_input):
    # Parse the json response for the best match's scientific name
    best_match = json_input["results"][0]["species"]["scientificNameWithoutAuthor"]
    confidence = json_input["results"][0]["score"]
    
    # Put toxicity data into variable
    with open("toxicity.json", "r", encoding="utf-8") as f:
        toxicity_data = json.load(f)

    # Set up Gemini API
    client = genai.Client()

    interaction = client.interactions.create(
        model = "gemini-3.5-flash-lite",
        input = f'''Parse the following JSON data for a key like {best_match}. 
        If there is a match or a name similar to {best_match}, return the "text" value associated with it.
        If there is no match or similar entries, return the name and " - Not toxic": 
        {toxicity_data}'''
    )
    
    return f"Confidence score: {confidence}\n{interaction.output_text}"
