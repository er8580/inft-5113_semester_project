import json
import os
from fnmatch import fnmatch
from google import genai
import util

# Full path to toxicity.json (next to this file), so it is found no matter where the app is launched from
TOXICITY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "toxicity.json")


# Helper method to convert text found in json response so it is easier to parse keys in toxicity source
def convert_text(name):
    # split() handles extra spaces/tabs, so "Rosa  canina" becomes "rosa-canina" (not "rosa--canina")
    return "-".join(name.strip().lower().split())


# Helper method that safely pulls the best match's species and genus out of the Pl@ntNet response
# Raises a readable error instead of a KeyError / IndexError / TypeError if the response is incomplete
def get_best_match_names(response):
    try:
        species_info = response["results"][0]["species"]
        best_match_species = species_info["scientificNameWithoutAuthor"]
    except (KeyError, IndexError, TypeError):
        raise ValueError("The Pl@ntNet response did not contain a usable identification.") from None

    # If the genus is missing, the genus is the first word of the species name (e.g. "Rosa canina" -> "Rosa")
    try:
        best_match_genus = species_info["genus"]["scientificNameWithoutAuthor"]
    except (KeyError, TypeError):
        best_match_genus = best_match_species.split()[0]

    return best_match_species, best_match_genus


# Helper method that reads the toxicity source; raises a readable error if it can't be read
def load_toxicity_data():
    try:
        with open(TOXICITY_FILE, "r", encoding="utf-8") as f:
            toxicity_data = json.load(f)
    except Exception as e:
        util.write_to_file(f"An error occurred while trying to read the toxicity source: {e}")
        raise Exception(f"Could not read the toxicity source (toxicity.json): {e}") from e

    # The search below expects a dictionary with plant names as keys
    if not isinstance(toxicity_data, dict):
        raise Exception("The toxicity source (toxicity.json) is not in the expected format.")

    return toxicity_data


# Returns true or false depending on if the species or genus could be found in toxicity source
def parse_toxicity_source(response):
    # Parse the json response for the best match's species and genus
    best_match_species, best_match_genus = get_best_match_names(response)

    # Convert genus and species into necessary format so that they can be found in toxicity source
    species_name = convert_text(best_match_species)
    genus_name = convert_text(best_match_genus)

    # Put toxicity data into variable
    toxicity_data = load_toxicity_data()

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
# Raises an Exception with a readable message if anything goes wrong (the GUI shows it to the user)
def get_gemini_response(response):
    # Parse the json response for the best match's scientific name
    best_match_species, _ = get_best_match_names(response)

    # Attempt to use Gemini API
    try:
        # Set up Gemini API
        client = genai.Client()

        # Set up prompt and interaction
        # (strings are joined with parentheses so no stray line breaks/indentation end up in the prompt)
        interaction = client.interactions.create(
            model = "gemini-3.5-flash-lite",
            input = ("Explain to an average person with no knowledge of botany the toxicity "
                     f"of the {best_match_species} plant. Under 50 words; If it is not toxic, say so.")
        )

        # An empty answer would otherwise show up as the text "None"
        answer = interaction.output_text
        if not answer or not answer.strip():
            raise ValueError("Gemini returned an empty response.")

        return answer.strip()

    except Exception as e:

        util.write_to_file(f"An error occurred while trying to call the Gemini API: {e}")
        raise Exception(f"Could not get a response from Gemini: {e}") from e