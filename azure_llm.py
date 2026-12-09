import os
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-10-21" ,
)

def pick_category(supplier):
    reply = client.chat.completions.create(
        model = "gpt-4.1-mini",
        temperature = 0,
         messages=[
            {"role": "system", "content": "You sort UK receipts for a self-employed taxi driver. Answer with exactly one word from this list: fuel, repairs, parking, car_wash, insurance, other. Tyres and parts count as repairs."},
            {"role": "user", "content": supplier},
        ],
    )
    return reply.choices[0].message.content.strip().lower()


if __name__ == "__main__":
    print(pick_category("TYRE WAREHOUSE YORKSHIRE LTD."))