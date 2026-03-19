import getpass
import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# if "GROQ_API_KEY" not in os.environ:
#     os.environ["GROQ_API_KEY"] = getpass.getpass("Enter your Groq API key: ")

# # os.environ["GROQ_API_KEY"] = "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"
load_dotenv()

# client = ChatGroq(
#     api_key=os.environ.get("GROQ_API_KEY"),
# )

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


    