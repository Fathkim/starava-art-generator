
import osmnx as ox
import matplotlib.pyplot as plt
import os

# Menentukan lokasi folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Folder untuk menyimpan hasil
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_road_network(latitude, longitude, radius):
    print("Mengambil data jaringan jalan dari OpenStreetMap...")

    # Mengambil jaringan jalan berdasarkan titik pusat dan radius
    graph = ox.graph_from_point(
        (latitude, longitude),
        dist=radius,
        network_type="walk",
        simplify=True
    )

    print("Data jaringan jalan berhasil diambil!")
    print(f"Jumlah node: {len(graph.nodes)}")
    print(f"Jumlah edge: {len(graph.edges)}")

    return graph


def save_road_network(graph):
    # Menyimpan graph ke file
    output_path = os.path.join(OUTPUT_DIR, "road_network.graphml")

    ox.save_graphml(graph, output_path)

    print(f"Road network berhasil disimpan: {output_path}")


def visualize_road_network(graph):
    # Menampilkan jaringan jalan
    fig, ax = ox.plot_graph(
        graph,
        figsize=(10, 10),
        node_size=0,
        edge_color="black",
        edge_linewidth=0.8,
        bgcolor="white"
    )

    plt.title("OpenStreetMap Road Network")
    plt.show()


if __name__ == "__main__":
    # Koordinat pusat area pengujian
    latitude = -6.9175
    longitude = 107.6191

    # Radius pengambilan jalan (meter)
    radius = 1500

    # Mengambil data jaringan jalan
    road_graph = get_road_network(latitude, longitude, radius)

    # Menyimpan graph
    save_road_network(road_graph)

    # Menampilkan graph
    visualize_road_network(road_graph)
