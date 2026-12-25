import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    timeout=30,
    max_retries=0,
)

model = os.getenv("OPENROUTER_MODEL")

print("Testing:", model)

try:
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        max_tokens=100,
        messages=[
            {
                "role": "user",
                "content": (
                    'Return only JSON: '
                    '{"status":"working"}'
                )
            }
        ],
    )

    print("SUCCESS")
    print("Returned model:", response.model)

    content = response.choices[0].message.content
    print("Response:", content)

    print("Parsed JSON:", json.loads(content))

except Exception as error:
    print("FAILED")
    print(error)