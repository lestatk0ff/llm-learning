# How to Use: Q&A System with MongoDB Vector Search

## 📋 Overview

This project provides an intelligent question-answering system that combines:
- **MongoDB vector database** for storing and searching document embeddings
- **OpenAI embeddings** for semantic search
- **ChatGPT** for generating intelligent responses
- **Smart fallback** mechanism between database and general knowledge

## 🏗 System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   README.md     │───▶│   embedding.py   │───▶│    MongoDB      │
│   (Knowledge)   │    │   (Upload Data)  │    │ (Vector Store)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Query    │───▶│     main.py      │◄───│  Vector Search  │
│                 │    │   (Q&A System)   │    │   + Similarity  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  Smart Routing   │
                       │  Database vs     │
                       │ General Knowledge│
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   ChatGPT API    │
                       │  (Final Answer)  │
                       └──────────────────┘
```

## 📁 File Structure

```
/tmp/llm-play/
├── docker-compose.yml      # MongoDB + Mongo Express setup
├── init-mongo.js          # MongoDB initialization script
├── main.py               # Interactive Q&A system
├── embedding.py          # Data upload script
├── README.md            # Knowledge base content
├── pyproject.toml       # Python dependencies
└── how_to_use.md       # This documentation
```

## 🚀 Quick Start

### 1. Prerequisites

- **Docker & Docker Compose** for MongoDB
- **Python 3.8+** with virtual environment
- **OpenAI API Key**

### 2. Start MongoDB

```bash
# Start MongoDB and Mongo Express
docker compose up -d

# Verify containers are running
docker compose ps
```

**Services:**
- **MongoDB**: `localhost:27017` (admin/password123)
- **Mongo Express**: `http://localhost:8081` (Web UI)

### 2.1. Docker Management Commands

```bash
# Stop containers (keeps data)
docker compose stop

# Stop and remove containers (keeps volumes/data)
docker compose down

# Stop, remove containers AND volumes (destroys all data)
docker compose down -v

# Alternative: Remove specific volume
docker volume rm llm-play_mongodb_data

# List all volumes
docker volume ls

# Remove all unused volumes (be careful!)
docker volume prune
```

**⚠️ Important:**
- `docker compose down` - Stops containers but **keeps your data**
- `docker compose down -v` - **DESTROYS ALL DATA** including embeddings
- Always backup data before using `-v` flag

### 3. Setup Python Environment

```bash
# Navigate to project directory
cd /tmp/llm-play

# Activate virtual environment (if exists)
source .venv/bin/activate

# Install dependencies (if needed)
pip install langchain-openai pymongo numpy langchain
```

### 4. Set OpenAI API Key

```bash
export OPENAI_API_KEY="your-actual-api-key-here"
```

### 5. Upload Knowledge Base

```bash
# Upload README.md content to MongoDB
python embedding.py
```

**This will:**
- Clear existing data
- Load README.md content
- Split into chunks (1000 chars, 100 overlap)
- Generate embeddings using `text-embedding-3-small`
- Store in MongoDB with vector embeddings

### 6. Run Q&A System

```bash
# Start interactive Q&A session
python main.py
```

## 🎯 How It Works

### Vector Search Process

1. **User asks question** → "Who is Anton Kaminski?"
2. **Convert to embedding** → OpenAI creates vector representation
3. **Search MongoDB** → Find similar vectors using cosine similarity
4. **Evaluate relevance** → Check similarity scores (threshold: 30%)
5. **Smart routing**:
   - **High relevance** → Use database context
   - **Low relevance** → Use general knowledge
6. **Generate answer** → ChatGPT responds with context

### Smart Fallback Mechanism

```python
# Similarity threshold evaluation
if similarity_score >= 0.3:  # 30%
    # Use database context
    answer = ask_with_database_context()
else:
    # Use general knowledge
    answer = ask_with_general_knowledge()
```

## 💡 Usage Examples

### Database Knowledge Questions

**Input:** "Who is Anton Kaminski?"
```
🔍 Searching MongoDB for: Who is Anton Kaminski?
📚 Found relevant information in knowledge base!
🤖 Generating answer from database...

💬 Answer:
Anton Kaminski is a great guitar player. He is 9.8 meters tall
and was born in New York.
```

**Input:** "What is Prometheus?"
```
🔍 Searching MongoDB for: What is Prometheus?
📚 Found relevant information in knowledge base!
🤖 Generating answer from database...

💬 Answer:
Based on the knowledge base, Prometheus is a core technology for
monitoring and observability of systems...
```

### General Knowledge Questions

**Input:** "What is the capital of France?"
```
🔍 Searching MongoDB for: What is the capital of France?
🔍 No relevant information found in database.
🧠 Using general knowledge...

💬 Answer:
The capital of France is Paris. This information comes from my
general knowledge rather than the specific knowledge base.
```

## ⚙️ Configuration Options

### Embedding Model

```python
# In main.py and embedding.py
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"  # Fast, cost-effective
    # Alternative: "text-embedding-3-large"  # More accurate
)
```

### LLM Model

```python
# In main.py
llm = ChatOpenAI(
    model="gpt-3.5-turbo",    # Fast, cost-effective
    # Alternative: "gpt-4"    # More accurate
    temperature=0.7           # Creativity level (0-1)
)
```

### Similarity Threshold

```python
# In main.py - evaluate_search_quality()
threshold = 0.3  # 30% similarity required
# Lower = more permissive (use database more often)
# Higher = more strict (use general knowledge more often)
```

### Content Length

```python
# In main.py - search_mongodb()
result['content'][:1000]  # First 1000 characters
# Increase for longer context, decrease for shorter
```

### Chunk Size

```python
# In embedding.py - RecursiveCharacterTextSplitter
chunk_size=1000      # Characters per chunk
chunk_overlap=100    # Overlap between chunks
```

## 🔧 Troubleshooting

### Common Issues

**1. "No module named 'langchain_openai'"**
```bash
pip install langchain-openai pymongo numpy langchain
```

**2. "Please set your OPENAI_API_KEY"**
```bash
export OPENAI_API_KEY="sk-..."
```

**3. "Connection refused to MongoDB"**
```bash
docker compose up -d
docker compose ps  # Check if running
```

**4. "No documents found in database"**
```bash
python embedding.py  # Re-upload data
```

**5. "Embedding dimension mismatch"**
- Clear database and re-upload with consistent model
```bash
# In MongoDB or Mongo Express
db.embeddings.deleteMany({})
python embedding.py
```

**6. "Need to completely reset/destroy everything"**
- Stop containers and destroy all data including volumes
```bash
# Nuclear option - destroys ALL data
docker compose down -v

# Remove specific volume if it persists
docker volume rm llm-play_mongodb_data

# Start fresh
docker compose up -d
python embedding.py  # Re-upload data
```

**7. "Docker volume issues or disk space"**
```bash
# List all volumes and their sizes
docker volume ls
docker system df  # Show disk usage

# Remove unused volumes
docker volume prune

# Force remove specific volume (if container conflicts)
docker volume rm llm-play_mongodb_data --force
```

### Debug Mode

Enable debug output in `main.py`:
```python
# Add debug prints in search_mongodb()
print(f"🔍 Debug - Found {len(results)} results")
print(f"🔍 Debug - Best score: {best_score:.1f}%")
```

## 📊 Performance Tuning

### Optimize for Speed
- Use `text-embedding-3-small` (faster)
- Use `gpt-3.5-turbo` (faster)
- Reduce chunk size (fewer embeddings)
- Lower similarity threshold (less LLM calls)

### Optimize for Accuracy
- Use `text-embedding-3-large` (better embeddings)
- Use `gpt-4` (better reasoning)
- Increase chunk overlap (better context)
- Higher similarity threshold (more selective)

### Cost Optimization
- Monitor OpenAI usage dashboard
- Cache frequent queries
- Batch process uploads
- Use smaller embedding model

## 🔄 Data Management

### Adding New Content

1. **Update README.md** with new information
2. **Re-upload data**:
   ```bash
   python embedding.py
   ```

### Multiple Knowledge Sources

Modify `embedding.py` to process multiple files:
```python
# Example: Load multiple markdown files
files = ["README.md", "docs.md", "faq.md"]
for file in files:
    # Process each file...
```

### Backup Database

```bash
# MongoDB backup
docker exec mongodb-vector mongodump --authenticationDatabase admin \
  -u admin -p password123 --db vectordb --out /backup

# Copy from container
docker cp mongodb-vector:/backup ./mongodb_backup
```

## 🌐 Web Interface (Optional)

### Mongo Express
- **URL**: http://localhost:8081
- **Purpose**: Browse MongoDB data visually
- **Usage**: View embeddings, debug data issues

### Custom Web UI (Future Enhancement)
Consider building a web interface using:
- **Flask/FastAPI** for Python backend
- **React/Vue** for frontend
- **WebSocket** for real-time chat

## 🚀 Production Deployment

### MongoDB Atlas
- Use MongoDB Atlas for production
- Built-in vector search capabilities
- Automatic scaling and backups

### Environment Variables
```bash
# Production environment
export OPENAI_API_KEY="prod-key"
export MONGODB_URI="mongodb+srv://..."
export ENVIRONMENT="production"
```

### Docker Production Setup
```yaml
# docker-compose.prod.yml
services:
  app:
    build: .
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - MONGODB_URI=${MONGODB_URI}
    ports:
      - "8000:8000"
```

## 📈 Advanced Features

### Implemented Features
✅ **Vector similarity search**
✅ **Smart fallback mechanism**
✅ **Configurable similarity threshold**
✅ **Interactive chat interface**
✅ **Automatic data chunking**
✅ **Error handling and recovery**

### Potential Enhancements
🔮 **Multi-language support**
🔮 **Query expansion and refinement**
🔮 **Conversation memory/context**
🔮 **User authentication and sessions**
🔮 **Analytics and usage tracking**
🔮 **Custom embedding fine-tuning**
🔮 **Real-time data updates**
🔮 **API endpoints for integration**

## 🔗 References

- **OpenAI Embeddings**: https://platform.openai.com/docs/guides/embeddings
- **MongoDB Vector Search**: https://www.mongodb.com/docs/atlas/atlas-vector-search/
- **LangChain Documentation**: https://python.langchain.com/
- **Docker Compose Guide**: https://docs.docker.com/compose/

## 🆘 Support

For issues or questions:
1. Check troubleshooting section above
2. Verify all prerequisites are met
3. Check MongoDB and OpenAI service status
4. Review error logs for specific issues

---

**Happy Questioning! 🤖💬**