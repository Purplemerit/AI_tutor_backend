import json
import chromadb

def load_from_json(json_file_path):
    """Load RAG dataset from JSON file"""
    
    with open(json_file_path, 'r') as f:
        documents = json.load(f)
    
    client = chromadb.Client()
    collection = client.get_or_create_collection(name="ai_tutor_kb")
    
    for doc in documents:
        collection.add(
            ids=[doc["id"]],
            documents=[doc["content"]],
            metadatas=[{
                "level": doc["level"],
                "topic": doc["topic"]
            }]
        )
    
    return collection

# Usage:
# collection = load_from_json("documents.json")
```

## JSON Format for Documents

```json
[
  {
    "id": "ai_5yo_001",
    "content": "Artificial Intelligence is like a super smart robot...",
    "level": "5_YEARS_OLD",
    "topic": "what_is_ai"
  },
  {
    "id": "ai_beginner_001",
    "content": "Artificial Intelligence refers to computer systems...",
    "level": "BEGINNER",
    "topic": "what_is_ai"
  }
]
```

## Update rag_pipeline.py to use this data

Replace the `load_knowledge_base()` function in your `rag_pipeline.py` with:

```python
def load_knowledge_base(self):
    """Load knowledge base using the structured dataset"""
    from load_rag_data import load_rag_dataset_docs  # Import if in separate file
    
    # Or inline the documents directly
    documents = [
        # ... (paste all documents from above)
    ]
    
    for doc in documents:
        self.collection.add(
            ids=[doc["id"]],
            documents=[doc["content"]],
            metadatas=[{"level": doc["level"], "topic": doc["topic"]}]
        )
    
    print(f"✓ Loaded {len(documents)} documents")