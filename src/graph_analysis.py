
import os
import osmnx as ox
import networkx as nx
import json

# Menentukan lokasi folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lokasi file graph
GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "road_network.graphml")

# Lokasi penyimpanan hasil analisis
OUTPUT_PATH = os.path.join(BASE_DIR, "outputs", "graph_analysis.json")


def load_road_graph():
    print("Memuat road network...")

    graph = ox.load_graphml(GRAPH_PATH)

    print("Road network berhasil dimuat!")

    return graph


def analyze_graph(graph):
    print("\n===== ANALISIS ROAD NETWORK =====")

    # Mengubah graph menjadi undirected graph
    undirected_graph = graph.to_undirected()

    # Menghitung connected components
    components = list(nx.connected_components(undirected_graph))

    # Mengurutkan komponen berdasarkan jumlah node
    components.sort(key=len, reverse=True)

    # Mengambil komponen terbesar
    largest_component = components[0]

    # Membuat graph dari komponen terbesar
    largest_graph = undirected_graph.subgraph(largest_component).copy()

    # Menghitung informasi graph
    total_nodes = len(graph.nodes)
    total_edges = len(graph.edges)
    total_components = len(components)

    largest_component_nodes = len(largest_graph.nodes)
    largest_component_edges = len(largest_graph.edges)

    print(f"Jumlah node: {total_nodes}")
    print(f"Jumlah edge: {total_edges}")
    print(f"Jumlah connected components: {total_components}")
    print(f"Node pada komponen terbesar: {largest_component_nodes}")
    print(f"Edge pada komponen terbesar: {largest_component_edges}")

    # Mengambil contoh data node
    node_samples = []

    for node_id, data in list(largest_graph.nodes(data=True))[:10]:
        node_samples.append({
            "node_id": str(node_id),
            "latitude": data["y"],
            "longitude": data["x"]
        })

    print("\n===== CONTOH NODE =====")

    for node in node_samples:
        print(node)

    # Menyimpan hasil analisis
    analysis_result = {
        "total_nodes": total_nodes,
        "total_edges": total_edges,
        "total_components": total_components,
        "largest_component_nodes": largest_component_nodes,
        "largest_component_edges": largest_component_edges,
        "sample_nodes": node_samples
    }

    return analysis_result


def save_analysis(result):
    with open(OUTPUT_PATH, "w") as file:
        json.dump(result, file, indent=4)

    print(f"\nHasil analisis disimpan di:")
    print(OUTPUT_PATH)


if __name__ == "__main__":
    road_graph = load_road_graph()

    analysis_result = analyze_graph(road_graph)

    save_analysis(analysis_result)
