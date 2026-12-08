import os
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-10-21" ,
)

reply = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[
        {"role": "user", "content": "In one word, which category is a receipt from BP Dewsbury Service Station: fuel, repairs, parking, car_wash, insurance or other?"},
    ],
)

print(reply.choices[0].message.content)