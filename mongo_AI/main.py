from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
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

# Initialize embeddings model and LLM
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.7
)


class EnhancedVectorStore:
    def __init__(self, collection, embeddings):
        self.collection = collection
        self.embeddings = embeddings

    def similarity_search(self, query, k=4):
        """Search for similar documents in the vector database."""
        query_embedding = self.embeddings.embed_query(query)

        # Get all documents from the collection
        all_docs = list(self.collection.find())

        if not all_docs:
            return []

        # Check embedding dimensions
        query_dim = len(query_embedding)
        first_doc_dim = len(all_docs[0]["embedding"])

        if query_dim != first_doc_dim:
            print("Error: Embedding dimension mismatch!")
            return []

        # Calculate similarities using numpy
        similarities = []
        for doc in all_docs:
            doc_embedding = doc["embedding"]
            query_vec = np.array(query_embedding)
            doc_vec = np.array(doc_embedding)
            similarity = np.dot(query_vec, doc_vec) / (np.linalg.norm(query_vec) * np.linalg.norm(doc_vec))
            similarities.append((doc, similarity))

        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x[1], reverse=True)
        results = []
        for doc, score in similarities[:k]:
            results.append({
                "content": doc["text"],
                "score": float(score),
                "source": doc.get("source", "unknown")
            })

        return results

    def get_document_count(self):
        """Get the number of documents in the collection."""
        return self.collection.count_documents({})


def search_mongodb(vector_store, query, top_k=3):
    """Search MongoDB for relevant information."""
    print(f"🔍 Searching MongoDB for: {query}")

    results = vector_store.similarity_search(query, k=top_k)

    if not results:
        return None, "No relevant information found in the database."

    # Format the search results
    context_parts = []
    for i, result in enumerate(results, 1):
        score_percentage = result["score"] * 100
        context_parts.append(
            f"[Result {i} - Similarity: {score_percentage:.1f}%]\n"
            f"Source: {result['source']}\n"
            f"Content: {result['content'][:1000]}{'...' if len(result['content']) > 1000 else ''}\n"
        )

    return results, "\n".join(context_parts)


def ask_llm_with_context(llm, question, context):
    """Ask the LLM a question with provided context from MongoDB."""

    # Create a simple prompt that clearly includes the context
    system_prompt = f"""You are a helpful AI assistant with access to a knowledge base.

IMPORTANT: You must carefully read and use the following context from the database to answer questions.
The context may contain the exact answer the user is looking for.

CONTEXT FROM DATABASE:
{context}

Based on the context above, answer the user's question. If the context contains information
about what the user is asking, use that information in your answer. Be specific and quote
relevant parts from the context."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question)
    ]

    # Get response from LLM
    response = llm.invoke(messages)
    return response.content


def ask_llm_general_knowledge(llm, question):
    """Ask the LLM using its general knowledge when database search fails."""

    system_prompt = """You are a helpful AI assistant. The user is asking a question that wasn't found
in the knowledge database, so please answer using your general knowledge. Be helpful and informative,
but also mention that this information comes from your general knowledge rather than the specific
knowledge base."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question)
    ]

    # Get response from LLM
    response = llm.invoke(messages)
    return response.content


def evaluate_search_quality(results, threshold=0.3):
    """Evaluate if the search results are relevant enough based on similarity scores."""
    if not results:
        return False

    # Check if the best result has a good similarity score
    best_score = max(result["score"] for result in results)
    return best_score >= threshold


def interactive_qa_session(vector_store, llm):
    """Run an interactive Q&A session."""
    print("\n" + "="*60)
    print("🤖 Interactive Q&A with MongoDB Vector Search")
    print("="*60)
    print(f"📊 Database contains {vector_store.get_document_count()} documents")
    print("💡 Ask questions and I'll search the database and provide answers!")
    print("🚪 Type 'quit', 'exit', or 'bye' to end the session")
    print("="*60)

    while True:
        try:
            # Get user question
            question = input("\n❓ Your question: ").strip()

            # Check for exit commands
            if question.lower() in ['quit', 'exit', 'bye', 'q']:
                print("\n👋 Thanks for using the Q&A system! Goodbye!")
                break

            if not question:
                print("Please enter a question.")
                continue

            print("\n" + "-"*40)

            # Search MongoDB for relevant context
            search_results, context = search_mongodb(vector_store, question, top_k=3)

            # Evaluate if the search results are good enough
            if search_results and evaluate_search_quality(search_results, threshold=0.3):
                print("📚 Found relevant information in knowledge base!")
                print("\n🤖 Generating answer from database...")
                answer = ask_llm_with_context(llm, question, context)
            else:
                print("🔍 No relevant information found in database.")
                print("🧠 Using general knowledge...")
                answer = ask_llm_general_knowledge(llm, question)

            print(f"\n💬 Answer:\n{answer}")
            print("\n" + "-"*40)

        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            print("Please try again.")


def main():
    """Main function for interactive Q&A system."""
    print("🚀 Starting Interactive Q&A System with MongoDB Vector Search...")

    # Create vector store
    vector_store = EnhancedVectorStore(collection, embeddings)

    # Check if database has documents
    doc_count = vector_store.get_document_count()
    if doc_count == 0:
        print("\n⚠️  No documents found in the MongoDB vector database!")
        print("📝 Please run 'python upload_data.py' first to populate the database.")
        print("💡 You can still ask general questions, but database search won't be available.")

        # Ask if user wants to continue anyway
        choice = input("\nDo you want to continue with general Q&A only? (y/n): ").lower()
        if choice not in ['y', 'yes']:
            print("Exiting...")
            return

    # Start interactive session
    interactive_qa_session(vector_store, llm)


if __name__ == "__main__":
    main()
