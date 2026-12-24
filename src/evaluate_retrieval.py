import chromadb

from src.retrieval import search
from src.vector_store import CHROMA_PATH, MODEL_NAME, docs_parser, get_collection

BOOK = "computer_networks_systems_approach.pdf"

# "answerable" maps each question to the pages or slides that answer it, by file.
# Most unanswerable questions are still networking, which is the hard case.
DATASETS = {
    "public": {
        "unit": "page",
        "answerable": {
            "How does TCP establish a connection?": {BOOK: {242, 243}},
            "What is a VLAN?": {BOOK: {127, 128, 129}},
            "How do switches avoid loops with the spanning tree algorithm?": {BOOK: {124, 125, 126, 127}},
            "How does link-state routing work?": {BOOK: {164, 165, 166, 167, 168, 169}},
            "How does a host get an IP address automatically?": {BOOK: {149, 150}},
            "How is an IP address translated to a physical address?": {BOOK: {146, 147, 148}},
            "What is the hidden node problem in wireless networks?": {BOOK: {93, 94}},
            "What is a subnet mask used for?": {BOOK: {142, 143, 144}},
            "What does a firewall do?": {BOOK: {413, 414, 415}},
            "How does TCP slow start work?": {BOOK: {308, 309, 310, 311}},
            "How is a domain name resolved to an address?": {BOOK: {453, 454, 455, 456, 457, 458, 459}},
            "How are IPv6 addresses written?": {BOOK: {198, 199, 200}},
            "What is ICMP used for?": {BOOK: {151}},
            "How does a token bucket limit traffic?": {BOOK: {334, 335}},
            "Which protocol is used to send email?": {BOOK: {420, 421, 423, 424, 425}},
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
        "unit": "slide",
        "answerable": {
            "What is the difference between a LAN and a WAN?": {
                "ITN_Module_1.pptx": {29, 30},
            },
            "What is a host?": {
                "ITN_Module_1.pptx": {19},
            },
            "Can a computer be a client and a server at the same time?": {
                "ITN_Module_1.pptx": {20},
                "ITN_Module_15.pptx": {17, 18, 19, 20},
            },
            "What does a router or a switch do in a network?": {
                "ITN_Module_1.pptx": {22},
            },
            "Which types of cable can carry network data?": {
                "ITN_Module_1.pptx": {23},
                "ITN_Module_4.pptx": {23, 24, 25, 26, 27, 34, 35, 36, 37, 38, 39, 41, 42, 43},
            },
            "What is the difference between a physical and a logical topology?": {
                "ITN_Module_1.pptx": {26},
                "ITN_Module_6.pptx": {17},
            },
            "Who can access an extranet?": {
                "ITN_Module_1.pptx": {32},
            },
            "How can I get internet at home?": {
                "ITN_Module_1.pptx": {34, 35},
                "ENSA_Module_7.pptx": {54, 57},
            },
            "How does a network keep working when a link fails?": {
                "ITN_Module_1.pptx": {44},
                "ITN_Module_17.pptx": {17},
                "ENSA_Module_11.pptx": {21},
            },
            "How can a network grow without losing performance?": {
                "ITN_Module_1.pptx": {45},
                "ENSA_Module_11.pptx": {20, 21, 22, 23, 24, 25},
            },
            "How is voice traffic given priority over other traffic?": {
                "ITN_Module_1.pptx": {46},
                "ITN_Module_17.pptx": {23},
                "ENSA_Module_9.pptx": {14, 22, 28, 29, 30, 31, 32, 33},
            },
            "Can employees use their own phones and laptops at work?": {
                "ITN_Module_1.pptx": {50},
            },
            "What are the types of cloud?": {
                "ITN_Module_1.pptx": {54, 55},
                "ENSA_Module_13.pptx": {13, 14, 15, 16, 18},
            },
            "How can I use the electrical wiring to connect devices?": {
                "ITN_Module_1.pptx": {57},
            },
            "How do I protect a network from viruses and hackers?": {
                "ITN_Module_1.pptx": {62, 63},
                "ITN_Module_16.pptx": {23, 24, 25, 26, 27, 28, 29},
                "ENSA_Module_3.pptx": {62, 63},
            },
            "What is the TCP three-way handshake?": {
                "ITN_Module_14.pptx": {37, 39, 40},
            },
            "How is an IP address translated to a MAC address?": {
                "ITN_Module_9.pptx": {10, 16, 17, 28},
            },
            "How do I shorten an IPv6 address?": {
                "ITN_Module_12.pptx": {20, 21},
            },
            "How does a switch learn which device is on each port?": {
                "ITN_Module_7.pptx": {27, 28, 29, 30},
                "SRWE_Module_2.pptx": {5, 6},
            },
            "How do I create a VLAN and assign a port to it?": {
                "SRWE_Module_3.pptx": {19, 20, 21, 22},
            },
            "How is the root bridge chosen in spanning tree?": {
                "SRWE_Module_5.pptx": {15, 18},
            },
            "What does PortFast do on an access port?": {
                "SRWE_Module_5.pptx": {35},
                "SRWE_Module_11.pptx": {38, 39, 40},
            },
            "What is the difference between LACP and PAgP?": {
                "SRWE_Module_6.pptx": {9, 10, 11, 12, 13},
            },
            "What are the steps for a client to get an address from DHCP?": {
                "SRWE_Module_7.pptx": {5, 6},
            },
            "What is HSRP used for?": {
                "SRWE_Module_9.pptx": {10, 11, 12, 13},
            },
            "What is a floating static route?": {
                "SRWE_Module_15.pptx": {27, 28, 29},
            },
            "How does OSPF calculate the cost of a route?": {
                "ENSA_Module_2.pptx": {50, 51, 58},
            },
            "How do I calculate a wildcard mask?": {
                "ENSA_Module_2.pptx": {25},
                "ENSA_Module_4.pptx": {19, 20, 21, 22, 23, 24, 25},
            },
            "What is the difference between a standard and an extended ACL?": {
                "ENSA_Module_4.pptx": {30, 31, 32, 33, 34, 35, 36, 37, 38},
            },
            "How can many private addresses share one public address?": {
                "ENSA_Module_6.pptx": {21, 23, 50, 51, 52, 53, 54, 55, 56},
            },
        },
        "unanswerable": [
            "How do I configure a VXLAN tunnel?",
            "What does a BGP route reflector do?",
            "How does EIGRP choose a feasible successor?",
            "How does BFD detect a failed link?",
            "What is segment routing?",
            "How do I expose a service in Kubernetes?",
            "How do I bake a chocolate cake?",
        ],
    },
}


def first_hit_rank(results: list[dict], correct: set[tuple[str, str]]) -> int | None:
    for rank, result in enumerate(results, start=1):
        if (result["source"], result["location"]) in correct:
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
    for question, answers in dataset["answerable"].items():
        results = search(question, collection, model)
        correct = {
            (source, f"{dataset['unit']} {number}")
            for source, numbers in answers.items()
            for number in numbers
        }
        ranks.append(first_hit_rank(results, correct))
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
