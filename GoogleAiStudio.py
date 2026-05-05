# To run this code you need to install the following dependencies:
# pip install google-genai

import base64
import os
from google import genai
from google.genai import types

from config import API_KEY


def generate():
    client = genai.Client(
        api_key = API_KEY,
    )

    model = "gemma-3n-e2b-it"
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="""Hey, help me with this.. """),
            ],
        ),
        types.Content(
            role="model",
            parts=[
                types.Part.from_text(text="""Hey there! 👋 I'm ready to help. Just tell me what you need assistance with. The more details you can give me, the better I can assist you. 

For example, tell me:

* **What are you trying to do?** (e.g., write a story, solve a math problem, understand a concept, debug code, etc.)
* **What have you tried already?** 
* **What are you stuck on?**
* **What kind of help are you looking for?** (e.g., brainstorming, explaining something, finding resources, writing code, etc.)

I'm here to help in any way I can! 😊



"""),
            ],
        ),
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="""INSERT_INPUT_HERE"""),
            ],
        ),
    ]
    generate_content_config = types.GenerateContentConfig(
        response_mime_type="text/plain",
    )

    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        print(chunk.text, end="")

if __name__ == "__main__":
    generate()
