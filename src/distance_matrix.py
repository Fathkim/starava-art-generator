
import os
import json
import numpy as np
import osmnx as ox
import networkx as nx

# Lokasi folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lokasi input
GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "road_network.graphml")
MAPPED_PATH = os.path.join(BASE_DIR, "outputs", "mapped_points.json")

# Lokasi output
OUTPUT_PATH = os.path.join(BASE_DIR, "outputs", "distance_matrix.npy")


def load_data():
    print("Memuat road network...")

    graph = ox.load_graphml(GRAPH_PATH)

    print("Road network berhasil dimuat!")

    print("Memuat mapped points...")

    with open(MAPPED_PATH, "r") as file:
        mapped_points = json.load(file)

    print(f"Jumlah titik: {len(mapped_points)}")

    return graph, mapped_points


def calculate_distance_matrix(graph, mapped_points):
    point_nodes = [
        int(point["node_id"])
        for point in mapped_points
    ]

    unique_nodes = list(set(point_nodes))

    print(f"\nJumlah node unik: {len(unique_nodes)}")
    print("Menghitung shortest path antar-node...")

    # Matriks jarak
    matrix = np.full(
        (len(point_nodes), len(point_nodes)),
        np.inf
    )

    # Menghitung jarak dari setiap node unik
    shortest_paths = {}

    for i, source_node in enumerate(unique_nodes):
        print(f"Progress: {i + 1}/{len(unique_nodes)}")

        distances = nx.single_source_dijkstra_path_length(
            graph,
            source=source_node,
            weight="length"
        )

        shortest_paths[source_node] = distances

    # Mengisi matriks jarak
    for i, node_a in enumerate(point_nodes):
        for j, node_b in enumerate(point_nodes):

            if node_b in shortest_paths[node_a]:
                matrix[i][j] = shortest_paths[node_a][node_b]

    return matrix


def save_distance_matrix(matrix):
    np.save(OUTPUT_PATH, matrix)

    print("\nMatriks jarak berhasil disimpan!")
    print(f"Lokasi: {OUTPUT_PATH}")


def display_matrix(matrix):
    print("\n===== DISTANCE MATRIX =====")
    print(f"Ukuran matriks: {matrix.shape}")
    print(f"Jarak node pertama ke dirinya sendiri: {matrix[0][0]}")
    print(f"Jarak titik 1 ke titik 2: {matrix[0][1]}")


if __name__ == "__main__":
    graph, mapped_points = load_data()

    distance_matrix = calculate_distance_matrix(
        graph,
        mapped_points
    )

    save_distance_matrix(distance_matrix)

    display_matrix(distance_matrix)
    