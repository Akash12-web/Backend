import google.generativeai as genai
import json
import re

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
# 🚀 TRANSPORT LLM
##########################################################
def generate_transport_llm(

    prompt
):

    try:

        response = model.generate_content(
            prompt
        )

        text = response.text.strip()

        ##################################################
        # 🔥 CLEAN JSON
        ##################################################
        text = re.sub(
            r"```json|```",
            "",
            text
        ).strip()

        ##################################################
        # ✅ RETURN JSON
        ##################################################
        return json.loads(text)

    except Exception as e:

        print(
            "Transport LLM Error:",
            e
        )

        return {

            "mode": "unknown",

            "message":
                "Transport unavailable"
        }