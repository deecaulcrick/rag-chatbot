import os 
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain.schema import Document
import chromadb



VECTORSTORE_PATH = "./vectorstore"

def get_embeddings():
    """Initialize the OpenAI embeddings model."""
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=os.getenv("OPENAI_API_KEY")
        )

def get_chroma_client():
    """
    Creates a ChromaDB client with explicit settings.
    This avoids the 'default_tenant does not exist' error
    that appears in newer versions of ChromaDB.
    """
    return chromadb.PersistentClient(
        path=VECTORSTORE_PATH,
        
    )


def build_vectorstore(chunks: list[Document]) -> Chroma:
    """Build a Chroma vector store from a list of Documents."""
    client = get_chroma_client()
    
    embedding = get_embeddings()

    db = Chroma.from_documents(
        documents=chunks,
        embedding=embedding,
        client=client,
        collection_name="context_ai"

    )

    print(f"Stored {len(chunks)} chunks in vector database.")
    return db

def load_vectorstore() -> Chroma:
    """Load the Chroma vector store from disk."""
    client = get_chroma_client()

    embedding = get_embeddings()

    return Chroma(
        client=client,
        embedding_function=embedding,
        collection_name="context_ai"
    )

def vectorstore_exists() -> bool:
    """Check if the vector store already exists on disk."""
    try:
        client = chromadb.PersistentClient(path=VECTORSTORE_PATH)
        collection = client.get_or_create_collection("context_ai")
        return collection.count() > 0
    except Exception:
        return False

    