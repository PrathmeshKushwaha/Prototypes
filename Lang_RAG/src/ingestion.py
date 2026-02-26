import os
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_qdrant import QdrantVectorStore
from langchain_huggingface import HuggingFaceEmbeddings

from qdrant_client import QdrantClient


QDRANT_PATH = "./storage/qdrant_db"
COLLECTION_NAME = "rag_collection"


def load_and_split(pdf_path: str):
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
    )

    return splitter.split_documents(docs)


from qdrant_client.models import VectorParams, Distance


def get_vectorstore():
    client = QdrantClient(path=QDRANT_PATH)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Get embedding dimension
    test_vector = embeddings.embed_query("test")
    vector_size = len(test_vector)

    # Create collection if it does not exist
    collections = [c.name for c in client.get_collections().collections]

    if COLLECTION_NAME not in collections:
        print("Creating Qdrant collection...")

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )

    return QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )


def ingest(pdf_path: str):
    print("Loading and splitting documents...")
    docs = load_and_split(pdf_path)

    print("Initializing vector store...")
    vectorstore = get_vectorstore()

    print("Adding documents to Qdrant...")
    vectorstore.add_documents(docs)

    print("Ingestion complete.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True, help="Path to PDF file")

    args = parser.parse_args()

    Path(QDRANT_PATH).mkdir(parents=True, exist_ok=True)

    ingest(args.pdf)