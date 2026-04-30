import os, httpx
from openai import AzureOpenAI
from dotenv import load_dotenv
load_dotenv()

def get_llm_client():
    return AzureOpenAI(
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
        http_client=httpx.Client(),
    )

def get_embedding_client():
    return AzureOpenAI(
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_version=os.getenv("AZURE_EMBEDDING_API_VERSION"),
        http_client=httpx.Client(),
    )

LLM_DEPLOYMENT   = os.getenv("AZURE_OPENAI_DEPLOYMENT")
EMBED_DEPLOYMENT = os.getenv("AZURE_EMBEDDING_DEPLOYMENT")

def chat_complete(messages: list, temperature: float = 0.7) -> str:
    r = get_llm_client().chat.completions.create(
        model=LLM_DEPLOYMENT, messages=messages, temperature=temperature)
    return r.choices[0].message.content.strip()

def get_embedding(text: str) -> list:
    r = get_embedding_client().embeddings.create(model=EMBED_DEPLOYMENT, input=text)
    return r.data[0].embedding
