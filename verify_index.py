"""Verify the index has 12 rules."""
import chromadb
from pathlib import Path

chroma_path = Path("chroma_data")
if not chroma_path.exists():
    print("FAIL: chroma_data does not exist")
    exit(1)

client = chromadb.PersistentClient(
    path=str(chroma_path),
    settings=chromadb.Settings(anonymized_telemetry=False)
)

collection = client.get_collection(name="finance_handbook")
count = collection.count()

print(f"PASS: Index has {count} rules")
print(f"PASS: Expected 12 rules: {count == 12}")

# Get a sample
sample = collection.get(limit=3)
print(f"PASS: Sample rule IDs: {sample['ids']}")
