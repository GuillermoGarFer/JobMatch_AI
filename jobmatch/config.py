from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OLLAMA = "http://localhost:11434"
QDRANT = "http://localhost:6333"
LLM = "gemma3:4b"
EMBED = "nomic-embed-text"
SEED = 42
TEMPERATURE = 0
TOP_K = 3
COLLECTION = "jobmatch_demo"
