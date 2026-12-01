
import os
import json
import osmnx as ox

# Lokasi project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# File input
GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "road_network.graphml")
CANDIDATE_PATH = os.path.join(BASE_DIR, "outputs", "candidate_nodes.json")


def load_data():
    print("Memuat road network...")
    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat candidate nodes...")
    with open(CANDIDATE_PATH, "r") as file:
        candidate_data = json.load(file)

    return graph, candidate_data


def validate_candidates(graph, candidate_data):
    total_points = len(candidate_data)
    valid_points = 0
    invalid_nodes = 0
    duplicate_nodes = 0
    empty_candidates = 0
    total_candidates = 0

    candidate_counts = []
    candidate_distances = []

    graph_node_ids = set(str(node) for node in graph.nodes)

    for point in candidate_data:
        candidates = point["candidates"]

        candidate_counts.append(len(candidates))
        total_candidates += len(candidates)

        if len(candidates) == 0:
            empty_candidates += 1
            continue

        node_ids = [
            candidate["node_id"]
            for candidate in candidates
        ]

        # Memeriksa node duplikat
        if len(node_ids) != len(set(node_ids)):
            duplicate_nodes += 1

        point_valid = True

        # Memeriksa apakah node tersedia dalam graph
        for candidate in candidates:
            if candidate["node_id"] not in graph_node_ids:
                invalid_nodes += 1
                point_valid = False

            candidate_distances.append(
                candidate["distance_meters"]
            )

        if point_valid:
            valid_points += 1

    # Statistik jarak
    if candidate_distances:
        min_distance = min(candidate_distances)
        max_distance = max(candidate_distances)
        average_distance = sum(candidate_distances) / len(candidate_distances)
    else:
        min_distance = 0
        max_distance = 0
        average_distance = 0

    print("\n===== CANDIDATE NODE VALIDATION =====")
    print(f"Total target points       : {total_points}")
    print(f"Target points valid      : {valid_points}")
    print(f"Target points kosong     : {empty_candidates}")
    print(f"Node tidak ditemukan    : {invalid_nodes}")
    print(f"Point dengan duplikat   : {duplicate_nodes}")
    print(f"Total kandidat node     : {total_candidates}")

    print("\n===== JUMLAH KANDIDAT =====")
    print(f"Minimum kandidat/point  : {min(candidate_counts)}")
    print(f"maksimum kandidat/point  : {max(candidate_counts)}")

    print("\n===== STATISTIK JARAK =====")
    print(f"Jarak minimum          : {min_distance:.2f} meter")
    print(f"Jarak maksimum         : {max_distance:.2f} meter")
    print(f"Jarak rata-rata        : {average_distance:.2f} meter")

    if (
        valid_points == total_points
        and invalid_nodes == 0
        and empty_candidates == 0
        and duplicate_nodes == 0
    ):
        print("\nSTATUS: VALID")
        print("Candidate nodes siap digunakan.")
    else:
        print("\nSTATUS: PERLU DIPERIKSA")
        print("Terdapat kandidat yang belum memenuhi validasi.")


if __name__ == "__main__":
    road_graph, candidate_data = load_data()

    validate_candidates(
        road_graph,
        candidate_data
    )
