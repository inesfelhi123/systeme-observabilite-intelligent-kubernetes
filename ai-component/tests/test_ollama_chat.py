import os
from langchain_ollama import ChatOllama
from langchain_core.caches import InMemoryCache
from langchain_core.globals import set_llm_cache

set_llm_cache(InMemoryCache())

llm = ChatOllama(
    model=os.environ.get("LLM", "llama3.1"),
    cache=True,
    temperature=0.2,
)

messages = [
    ("system", "You are a DevOps assistant analyzing logs."),
    ("human", "Sample error log from Grafana")
]

analysis = llm.invoke(messages).content
print("Analysis from Ollama:\n", analysis)
