
import os
import json
import numpy as np
import osmnx as ox
import matplotlib.pyplot as plt

# Lokasi folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lokasi file input
GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "road_network.graphml")
POINTS_PATH = os.path.join(BASE_DIR, "outputs", "normalized_points.npy")

# Lokasi file output
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
MAPPED_POINTS_PATH = os.path.join(OUTPUT_DIR, "mapped_points.npy")
MAPPED_DATA_PATH = os.path.join(OUTPUT_DIR, "mapped_points.json")


def load_data():
    print("Memuat road network...")

    graph = ox.load_graphml(GRAPH_PATH)

    print("Road network berhasil dimuat!")

    print("Memuat normalized points...")

    points = np.load(POINTS_PATH)

    print("Normalized points berhasil dimuat!")
    print(f"Jumlah titik target: {len(points)}")

    return graph, points


def map_points_to_coordinates(graph, points):
    # Mengambil batas koordinat road network
    nodes = ox.graph_to_gdfs(graph, edges=False)

    min_lon = nodes.geometry.x.min()
    max_lon = nodes.geometry.x.max()

    min_lat = nodes.geometry.y.min()
    max_lat = nodes.geometry.y.max()

    mapped_points = []

    for point in points:
        x = point[0]
        y = point[1]

        # Mengubah koordinat normalisasi menjadi koordinat geografis
        longitude = min_lon + (x * (max_lon - min_lon))

        # Y gambar dibalik: bagian atas gambar = latitude terbesar
        latitude = max_lat - (y * (max_lat - min_lat))

        # Mencari node jalan terdekat
        nearest_node = ox.distance.nearest_nodes(
            graph,
            X=longitude,
            Y=latitude
        )

        node_data = graph.nodes[nearest_node]

        mapped_points.append({
            "target_x": float(x),
            "target_y": float(y),
            "latitude": float(node_data["y"]),
            "longitude": float(node_data["x"]),
            "node_id": str(nearest_node)
        })

    return mapped_points


def save_mapped_points(mapped_points):
    # Menyimpan koordinat dalam format NumPy
    coordinates = np.array([
        [point["longitude"], point["latitude"]]
        for point in mapped_points
    ])

    np.save(MAPPED_POINTS_PATH, coordinates)

    # Menyimpan data lengkap dalam JSON
    with open(MAPPED_DATA_PATH, "w") as file:
        json.dump(mapped_points, file, indent=4)

    print("\nMapping berhasil disimpan!")
    print(f"NumPy: {MAPPED_POINTS_PATH}")
    print(f"JSON: {MAPPED_DATA_PATH}")


def visualize_mapping(graph, mapped_points):
    fig, ax = ox.plot_graph(
        graph,
        figsize=(12, 12),
        node_size=0,
        edge_color="gray",
        edge_linewidth=0.5,
        bgcolor="white",
        show=False,
        close=False
    )

    latitudes = [
        point["latitude"]
        for point in mapped_points
    ]

    longitudes = [
        point["longitude"]
        for point in mapped_points
    ]

    ax.scatter(
        longitudes,
        latitudes,
        color="red",
        s=20,
        zorder=5
    )

    ax.set_title("Image Points Mapped to Road Network")

    plt.show()


if __name__ == "__main__":
    road_graph, normalized_points = load_data()

    mapped_points = map_points_to_coordinates(
        road_graph,
        normalized_points
    )

    print("\n===== HASIL MAPPING =====")
    print(f"Jumlah titik berhasil dipetakan: {len(mapped_points)}")

    for point in mapped_points[:10]:
        print(point)

    save_mapped_points(mapped_points)

    visualize_mapping(
        road_graph,
        mapped_points
    )
