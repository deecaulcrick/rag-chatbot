import os 
import requests
from bs4 import BeautifulSoup
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

def load_pdf(path:str) -> list[Document]:
    """Load a PDF file and return a list of Documents (one per page)."""
    loader = PyPDFLoader(path)
    return loader.load()

def load_docs(path:str) -> list[Document]:
    """Load a DOCX file and return it as a list of Documents."""
    loader = Docx2txtLoader(path)
    return loader.load()

def load_url(url:str) -> list[Document]:
    """Load a webpage and return its content as a list of Documents."""
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, 'html.parser')

    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)

    return [Document(page_content=text, metadata={"source": url})]

def load_documents(sources:list[str]) -> list[Document]:
    """Load documents from a list of sources (file paths or URLs)."""
    all_docs = []

    for source in sources:
        print(f"loading: {source}")

        if source.startswith("http://") or source.startswith("https://"):
            docs = load_url(source)
        elif source.lower().endswith(".pdf"):
            docs = load_pdf(source)
        elif source.lower().endswith(".docx"):
            docs = load_docs(source)
        else:
            print(f"Skipping unsupported file type: {source}")
            continue

        all_docs.extend(docs)

    return all_docs

def chunk_documents(docs: list[Document]) -> list[Document]:
    """Split documents into smaller chunks for better processing."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ",  " ", ""]
    )

    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks")
    return chunks


    