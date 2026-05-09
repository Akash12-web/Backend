import google.generativeai as genai

from config.api_keys import (
    GEMINI_API_KEY
)

##########################################################
# 🔑 CONFIGURE GEMINI
##########################################################
genai.configure(
    api_key=GEMINI_API_KEY
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

##########################################################
# 🌍 PLACE DESCRIPTION
##########################################################
def generate_place_description(

    place_name
):

    prompt = f"""

    Give a short tourist-friendly
    description about:

    {place_name}

    Keep it under 40 words.
    """

    try:

        response = model.generate_content(
            prompt
        )

        return response.text.strip()

    except Exception as e:

        print(
            "Description Error:",
            e
        )

        return "Popular tourist destination."