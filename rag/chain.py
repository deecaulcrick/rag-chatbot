import os
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_anthropic import Anthropic
from langchain_chroma import Chroma

# This prompt is critical. It tells the LLM:
# 1. Only use the provided context (no making things up)
# 2. Cite the source
# 3. Admit when it doesn't know
PROMPT_TEMPLATE = """You are a helpful assistant that answers questions based strictly on the provided context. Do not use any outside knowledge.

If the answer is not contained in the context below, respond with:
"I couldn't find that information in the provided documents."

Always end your answer by mentioning which document or source it came from.

Context:
{context}

Question: {question}

Answer:"""

def get_llm():
    """Initialize the language model (LLM) for question answering."""
    
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model="claude-sonnet-4-20250514",
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            temperature=0.0
        )
    
    elif provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3"),
            temperature=0.0
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model="gpt-4o",
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0.0
        )
    
def build_chain(vectorstore: Chroma) -> RetrievalQA:
    """Build the Retrieval chain using the provided vector store."""
    llm = get_llm()

    prompt = PromptTemplate(
        template=PROMPT_TEMPLATE,
        input_variables=["context", "question"]
    )

    retriever = vectorstore.as_retriever(
        search_type ="similarity",
        search_kwargs={"k": 5}
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": prompt}
    )
    return chain