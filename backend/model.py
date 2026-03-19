import getpass
import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv


load_dotenv()


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2
)

def working_llm(message):
    response = llm.invoke(message)
    return response.content

# result = working_llm("hello how are you")
# print(result)


    