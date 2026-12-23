import chromadb

from src.retrieval import search
from src.vector_store import CHROMA_PATH, MODEL_NAME, get_collection

# Question -> slides of ITN_Module_1.pptx that answer it.
ANSWERABLE = {
    "What is the difference between a LAN and a WAN?": {29, 30},
    "What is a host?": {19},
    "Can a computer be a client and a server at the same time?": {20},
    "What does a router or a switch do in a network?": {22},
    "Which types of cable can carry network data?": {23},
    "What is the difference between a physical and a logical topology?": {26},
    "Who can access an extranet?": {32},
    "How can I get internet at home?": {34, 35},
    "How does a network keep working when a link fails?": {44},
    "How can a network grow without losing performance?": {45},
    "How is voice traffic given priority over other traffic?": {46},
    "Can employees use their own phones and laptops at work?": {50},
    "What are the types of cloud?": {54, 55},
    "How can I use the electrical wiring to connect devices?": {57},
    "How do I protect a network from viruses and hackers?": {62, 63},
}

# Not covered by Module 1. Most are still networking, which is the hard case.
UNANSWERABLE = [
    "How does OSPF choose the best route?",
    "How do I configure a VLAN on a switch?",
    "How do I calculate a subnet mask?",
    "What does the spanning tree protocol do?",
    "How does DHCP assign an IP address?",
    "What is the TCP three-way handshake?",
    "How do I bake a chocolate cake?",
]


def first_hit_rank(results: list[dict], expected_slides: set[int]) -> int | None:
    for rank, result in enumerate(results, start=1):
        if result["slide_number"] in expected_slides:
            return rank

    return None


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL_NAME)
    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)))

    ranks = []
    answerable_scores = []
    print("--- Answerable: rank of the first correct slide, best score ---")
    for question, expected_slides in ANSWERABLE.items():
        results = search(question, collection, model)
        ranks.append(first_hit_rank(results, expected_slides))
        answerable_scores.append(results[0]["score"])
        print(f"{str(ranks[-1]):>4}  {results[0]['score']:.2f}  {question}")

    unanswerable_scores = []
    print("\n--- Unanswerable: best score ---")
    for question in UNANSWERABLE:
        unanswerable_scores.append(search(question, collection, model)[0]["score"])
        print(f"      {unanswerable_scores[-1]:.2f}  {question}")

    print()
    for k in (1, 3, 5):
        hits = sum(rank is not None and rank <= k for rank in ranks)
        print(f"Hit rate @{k}: {hits}/{len(ranks)}")

    print("\nThreshold  answerable kept  unanswerable rejected")
    for threshold in (0.30, 0.35, 0.40, 0.45, 0.50):
        kept = sum(score >= threshold for score in answerable_scores)
        rejected = sum(score < threshold for score in unanswerable_scores)
        print(
            f"{threshold:.2f}       {kept}/{len(answerable_scores)}"
            f"            {rejected}/{len(unanswerable_scores)}"
        )
