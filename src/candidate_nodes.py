
import os
import json
import numpy as np
import osmnx as ox

# Lokasi folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# File input
GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "road_network.graphml")
POINTS_PATH = os.path.join(BASE_DIR, "outputs", "normalized_points.npy")

# File output
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "candidate_nodes.json")

# Parameter
MAX_CANDIDATES = 5


def load_data():
    print("Memuat road network...")

    graph = ox.load_graphml(GRAPH_PATH)

    print("Road network berhasil dimuat!")
    print(f"Jumlah node jalan: {len(graph.nodes)}")

    print("\nMemuat normalized points...")

    points = np.load(POINTS_PATH)

    print(f"Jumlah target points: {len(points)}")

    return graph, points


def calculate_distance(lat1, lon1, lat2, lon2):
    # Menghitung jarak geografis menggunakan Haversine
    earth_radius = 6371000

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(delta_lon / 2) ** 2
    )

    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

    return earth_radius * c


def generate_candidate_nodes(graph, points):
    print("\nMencari candidate road nodes...")

    nodes = ox.graph_to_gdfs(graph, edges=False)

    min_lon = nodes.geometry.x.min()
    max_lon = nodes.geometry.x.max()

    min_lat = nodes.geometry.y.min()
    max_lat = nodes.geometry.y.max()

    # Menyimpan seluruh node jalan
    road_nodes = []

    for node_id, node_data in graph.nodes(data=True):
        road_nodes.append({
            "node_id": str(node_id),
            "latitude": float(node_data["y"]),
            "longitude": float(node_data["x"])
        })

    candidate_data = []

    for index, point in enumerate(points):
        x = float(point[0])
        y = float(point[1])

        # Mengubah normalized points menjadi koordinat geografis
        target_lon = min_lon + x * (max_lon - min_lon)
        target_lat = max_lat - y * (max_lat - min_lat)

        distances = []

        # Menghitung jarak target ke seluruh node jalan
        for node in road_nodes:
            distance = calculate_distance(
                target_lat,
                target_lon,
                node["latitude"],
                node["longitude"]
            )

            distances.append({
                "node_id": node["node_id"],
                "distance_meters": float(distance)
            })

        # Mengurutkan berdasarkan jarak terdekat
        distances.sort(key=lambda item: item["distance_meters"])

        # Mengambil maksimal 5 node terdekat
        candidates = distances[:MAX_CANDIDATES]

        candidate_data.append({
            "point_index": index,
            "target_x": x,
            "target_y": y,
            "target_latitude": float(target_lat),
            "target_longitude": float(target_lon),
            "candidates": candidates
        })

        if (index + 1) % 10 == 0:
            print(f"Progress: {index + 1}/{len(points)} points")

    return candidate_data


def save_candidate_nodes(candidate_data):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(OUTPUT_PATH, "w") as file:
        json.dump(candidate_data, file, indent=4)

    print("\nCandidate nodes berhasil disimpan!")
    print(f"File: {OUTPUT_PATH}")


def display_results(candidate_data):
    print("\n===== CANDIDATE NODES =====")
    print(f"Jumlah target points: {len(candidate_data)}")
    print(f"Maksimal kandidat per point: {MAX_CANDIDATES}")

    for point in candidate_data[:3]:
        print(f"\nTarget Point {point['point_index']}")

        for candidate in point["candidates"]:
            print(
                f"Node: {candidate['node_id']} | "
                f"Jarak: {candidate['distance_meters']:.2f} meter"
            )


if __name__ == "__main__":
    road_graph, normalized_points = load_data()

    candidate_nodes = generate_candidate_nodes(
        road_graph,
        normalized_points
    )

    save_candidate_nodes(candidate_nodes)

    display_results(candidate_nodes)
