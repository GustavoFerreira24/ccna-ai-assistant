from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "A LAN connects devices within a small geographical area.",
    "How do I connect the computers in my office?",
    "OSPF is a link-state routing protocol.",
]

embeddings = model.encode(sentences)

print(f"Shape: {embeddings.shape}")
print(f"First 5 numbers of sentence 0: {embeddings[0][:5]}\n")

similarities = model.similarity(embeddings, embeddings)

for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        print(f"{similarities[i][j]:.2f}  {sentences[i]!r} <-> {sentences[j]!r}")
