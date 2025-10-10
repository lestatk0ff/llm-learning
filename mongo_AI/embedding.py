from langchain_openai import OpenAIEmbeddings
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from pymongo import MongoClient
import numpy as np
import os

# Check if OpenAI API key is set
if "OPENAI_API_KEY" not in os.environ:
    print("Please set your OPENAI_API_KEY environment variable")
    print("Example: export OPENAI_API_KEY='your-api-key-here'")
    exit(1)

# MongoDB connection
client = MongoClient("mongodb://admin:password123@localhost:27017/")
db = client["vectordb"]
collection = db["embeddings"]

# Initialize embeddings model
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"  # OpenAI's latest embedding model
)


# Simple vector store class for local MongoDB
class SimpleVectorStore:
    def __init__(self, collection, embeddings):
        self.collection = collection
        self.embeddings = embeddings

    def add_documents(self, documents):
        docs_to_insert = []
        for i, doc in enumerate(documents):
            embedding = self.embeddings.embed_query(doc.page_content)
            docs_to_insert.append({
                "text": doc.page_content,
                "embedding": embedding,
                "source": "README.md",
                "chunk_id": i
            })

        if docs_to_insert:
            self.collection.insert_many(docs_to_insert)
            print(f"Successfully inserted {len(docs_to_insert)} document chunks into the vector database.")

    def similarity_search(self, query, k=4):
        query_embedding = self.embeddings.embed_query(query)

        # Get all documents from the collection
        all_docs = list(self.collection.find())

        if not all_docs:
            print("No documents found in the collection.")
            return []

        # Check embedding dimensions
        query_dim = len(query_embedding)
        first_doc_dim = len(all_docs[0]["embedding"])

        if query_dim != first_doc_dim:
            print("Error: Embedding dimension mismatch!")
            print(f"Query embedding: {query_dim} dimensions")
            print(f"Stored embeddings: {first_doc_dim} dimensions")
            print("Clearing collection and re-adding documents...")
            self.collection.delete_many({})
            return []

        # Calculate similarities using numpy
        similarities = []
        for doc in all_docs:
            doc_embedding = doc["embedding"]
            # Calculate cosine similarity using numpy
            query_vec = np.array(query_embedding)
            doc_vec = np.array(doc_embedding)
            similarity = np.dot(query_vec, doc_vec) / (np.linalg.norm(query_vec) * np.linalg.norm(doc_vec))
            similarities.append((doc, similarity))

        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x[1], reverse=True)
        results = []
        for doc, score in similarities[:k]:
            results.append(Document(page_content=doc["text"]))

        return results


def load_readme_file():
    """Load and process the README.md file."""
    try:
        with open("README.md", "r", encoding="utf-8") as file:
            content = file.read()

        # Split the document into chunks for better processing
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100,
            length_function=len,
        )

        # Create Document objects from the chunks
        chunks = text_splitter.split_text(content)
        documents = [Document(page_content=chunk) for chunk in chunks]

        print(f"README.md loaded and split into {len(documents)} chunks.")
        return documents

    except FileNotFoundError:
        print("Error: README.md file not found in the current directory.")
        return []
    except Exception as e:
        print(f"Error loading README.md: {str(e)}")
        return []


def main():
    """Main function to upload README.md to MongoDB vector database."""
    print("Starting README.md upload to MongoDB vector database...")

    # Create vector store
    vector_store = SimpleVectorStore(collection, embeddings)

    # Clear existing data to start fresh
    print("Clearing existing data...")
    collection.delete_many({})

    # Load README.md file
    documents = load_readme_file()

    if not documents:
        print("No documents to process. Exiting.")
        return

    # Add documents to vector store
    print("Processing and uploading documents...")
    vector_store.add_documents(documents)

    print("\nUpload completed successfully!")

    # Test the vector search with a sample query
    print("\nTesting vector search...")
    test_query = "What is Prometheus?"
    results = vector_store.similarity_search(test_query, k=2)

    print(f"\nSearch results for '{test_query}':")
    for i, doc in enumerate(results, 1):
        print(f"\n--- Result {i} ---")
        print(doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content)


if __name__ == "__main__":
    main()
