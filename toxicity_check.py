import json
from fnmatch import fnmatch
from google import genai


# Helper method to convert text found in json response so it is easier to parse keys in toxicity source
def convert_text(name):
    return name.strip().lower().replace(" ", "-")


# Returns true or false depending on if the species or genus could be found in toxicity source
def get_toxicity_response(response):
    # Parse the json response for the best match's species and genus
    best_match_species = response["results"][0]["species"]["scientificNameWithoutAuthor"]
    best_match_genus = response["results"][0]["species"]["genus"]["scientificNameWithoutAuthor"]

    # Convert genus and species into necessary format so that they can be found in toxicity source
    species_name = convert_text(best_match_species)
    genus_name = convert_text(best_match_genus)

    # Put toxicity data into variable
    with open("toxicity.json", "r", encoding="utf-8") as f:
        toxicity_data = json.load(f)

    # Initialize variables needed to search for species and genus names
    names_to_search_for = (species_name, genus_name)
    genus_pattern = f"*{genus_name}*"
    species_pattern = f"*{species_name}*"
    match = None

    # Parse toxicity source for species and genus names
    # If either are present in the json data, put it into match variable and exit the loop
    for key in toxicity_data:
        lower_key = key.lower()
        if (lower_key in names_to_search_for or fnmatch(lower_key, genus_pattern) or fnmatch(lower_key, species_pattern)):
            match = key
            break

    # If a there were any names like the genus/species name in the toxicity source, return True
    if match is not None:
        return True
    else:
        return False


# Calls Gemini API to parse JSON response
def get_gemini_response(response):
    # Parse the json response for the best match's scientific name
    best_match_species = response["results"][0]["species"]["scientificNameWithoutAuthor"]
    confidence = response["results"][0]["score"]

    # Put toxicity data into variable
    with open("toxicity.json", "r", encoding="utf-8") as f:
        toxicity_data = json.load(f)

    # Set up Gemini API
    client = genai.Client()

    interaction = client.interactions.create(
        model = "gemini-3.5-flash-lite",
        input = f'''Parse the following JSON data for a key like {best_match_species}. 
        If there is a match or a name similar to {best_match_species}, return the "text" value associated with it.: 
        {toxicity_data}'''
    )

    return f"{interaction.output_text}"