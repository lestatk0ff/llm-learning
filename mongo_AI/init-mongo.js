// Switch to vectordb database
db = db.getSiblingDB('vectordb');

// Create a user for the vectordb database
db.createUser({
  user: 'vectoruser',
  pwd: 'vectorpass',
  roles: ['readWrite']
});

// Create a sample collection with vector search index
db.createCollection('embeddings');

print('Vector database initialized successfully');