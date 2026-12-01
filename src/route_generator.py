
import os
import json
import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt

# Lokasi folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lokasi input
GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "road_network.graphml")
MAPPED_PATH = os.path.join(BASE_DIR, "outputs", "mapped_points.json")

# Lokasi output
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
ROUTE_PATH = os.path.join(OUTPUT_DIR, "baseline_route.json")


def load_data():
    print("Memuat road network...")
    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat mapped points...")
    with open(MAPPED_PATH, "r") as file:
        mapped_points = json.load(file)

    print(f"Jumlah mapped points: {len(mapped_points)}")

    return graph, mapped_points


def generate_route(graph, mapped_points):
    print("\nMembuat baseline route...")

    # Menggunakan graph undirected agar baseline dapat
    # menghubungkan node tanpa terhambat arah edge
    undirected_graph = graph.to_undirected()

    # Mengambil urutan node dari mapped points
    target_nodes = [
        int(point["node_id"])
        for point in mapped_points
    ]

    route = []

    for i in range(len(target_nodes) - 1):
        start_node = target_nodes[i]
        end_node = target_nodes[i + 1]

        # Jika kedua titik sama, tidak perlu mencari path
        if start_node == end_node:
            if not route:
                route.append(start_node)
            continue

        try:
            segment = nx.shortest_path(
                undirected_graph,
                source=start_node,
                target=end_node,
                weight="length"
            )

            # Menghindari node yang berulang pada sambungan segment
            if route:
                route.extend(segment[1:])
            else:
                route.extend(segment)

        except nx.NetworkXNoPath:
            print(f"Tidak ada jalur antara {start_node} dan {end_node}")

    print("Baseline route berhasil dibuat!")
    print(f"Jumlah node pada route: {len(route)}")

    return route


def calculate_route_length(graph, route):
    total_distance = 0

    for i in range(len(route) - 1):
        start_node = route[i]
        end_node = route[i + 1]

        # Mengambil panjang edge
        edge_data = graph.get_edge_data(start_node, end_node)

        if edge_data is None:
            edge_data = graph.get_edge_data(end_node, start_node)

        if edge_data:
            # Jika terdapat beberapa edge antara dua node,
            # gunakan edge dengan panjang terkecil
            shortest_edge = min(
                edge_data.values(),
                key=lambda data: data.get("length", float("inf"))
            )

            total_distance += shortest_edge.get("length", 0)

    return total_distance


def save_route(graph, route, total_distance):
    route_data = {
        "route_nodes": [str(node) for node in route],
        "total_nodes": len(route),
        "total_distance_meters": total_distance
    }

    with open(ROUTE_PATH, "w") as file:
        json.dump(route_data, file, indent=4)

    print("\nBaseline route disimpan!")
    print(f"File: {ROUTE_PATH}")


def visualize_route(graph, route):
    print("\nMenampilkan baseline route...")

    fig, ax = ox.plot_graph_route(
        graph,
        route,
        route_color="red",
        route_linewidth=3,
        node_size=0,
        edge_color="gray",
        edge_linewidth=0.5,
        bgcolor="white",
        figsize=(12, 12)
    )

    ax.set_title("Baseline Route - Shortest Path")
    plt.show()


if __name__ == "__main__":
    road_graph, mapped_points = load_data()

    baseline_route = generate_route(
        road_graph,
        mapped_points
    )

    route_distance = calculate_route_length(
        road_graph,
        baseline_route
    )

    print("\n===== BASELINE ROUTE =====")
    print(f"Jumlah node route: {len(baseline_route)}")
    print(f"Total jarak: {route_distance:.2f} meter")
    print(f"Total jarak: {route_distance / 1000:.2f} km")

    save_route(
        road_graph,
        baseline_route,
        route_distance
    )

    visualize_route(
        road_graph,
        baseline_route
    )
