import chromadb

from src.retrieval import search
from src.vector_store import CHROMA_PATH, MODEL_NAME, docs_parser, get_collection

# "answerable" maps each question to the slides or pages of "source" that answer it.
# Most unanswerable questions are still networking, which is the hard case.
DATASETS = {
    "public": {
        "source": "computer_networks_systems_approach.pdf",
        "unit": "page",
        "answerable": {
            "How does TCP establish a connection?": {242, 243},
            "What is a VLAN?": {127, 128, 129},
            "How do switches avoid loops with the spanning tree algorithm?": {124, 125, 126, 127},
            "How does link-state routing work?": {164, 165, 166, 167, 168, 169},
            "How does a host get an IP address automatically?": {149, 150},
            "How is an IP address translated to a physical address?": {146, 147, 148},
            "What is the hidden node problem in wireless networks?": {93, 94},
            "What is a subnet mask used for?": {142, 143, 144},
            "What does a firewall do?": {413, 414, 415},
            "How does TCP slow start work?": {308, 309, 310, 311},
            "How is a domain name resolved to an address?": {453, 454, 455, 456, 457, 458, 459},
            "How are IPv6 addresses written?": {198, 199, 200},
            "What is ICMP used for?": {151},
            "How does a token bucket limit traffic?": {334, 335},
            "Which protocol is used to send email?": {420, 421, 423, 424, 425},
        },
        "unanswerable": [
            "How does EIGRP choose a feasible successor?",
            "How do I configure HSRP on two routers?",
            "How do I bundle links with EtherChannel?",
            "What does PortFast do on an access port?",
            "How do I write a wildcard mask in an access list?",
            "Which command shows the routing table on a Cisco router?",
            "How do I bake a chocolate cake?",
        ],
    },
    "private": {
        "source": "ITN_Module_1.pptx",
        "unit": "slide",
        "answerable": {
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
        },
        "unanswerable": [
            "How does OSPF choose the best route?",
            "How do I configure a VLAN on a switch?",
            "How do I calculate a subnet mask?",
            "What does the spanning tree protocol do?",
            "How does DHCP assign an IP address?",
            "What is the TCP three-way handshake?",
            "How do I bake a chocolate cake?",
        ],
    },
}


def first_hit_rank(results: list[dict], source: str, locations: set[str]) -> int | None:
    for rank, result in enumerate(results, start=1):
        if result["source"] == source and result["location"] in locations:
            return rank

    return None


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    args = docs_parser().parse_args()
    dataset = DATASETS[args.docs]

    model = SentenceTransformer(MODEL_NAME)
    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)), args.docs)

    ranks = []
    answerable_scores = []
    print("--- Answerable: rank of the first correct chunk, best score ---")
    for question, numbers in dataset["answerable"].items():
        results = search(question, collection, model)
        locations = {f"{dataset['unit']} {number}" for number in numbers}
        ranks.append(first_hit_rank(results, dataset["source"], locations))
        answerable_scores.append(results[0]["score"])
        print(f"{str(ranks[-1]):>4}  {results[0]['score']:.2f}  {question}")

    unanswerable_scores = []
    print("\n--- Unanswerable: best score ---")
    for question in dataset["unanswerable"]:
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
