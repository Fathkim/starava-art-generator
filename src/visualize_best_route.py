
import os
import json
import osmnx as ox
import folium

# ==========================================
# PATH CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

GRAPH_PATH = os.path.join(OUTPUT_DIR, "road_network.graphml")
ROUTE_PATH = os.path.join(OUTPUT_DIR, "ga_best_route.json")

OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "ga_best_route_map.html"
)


# ==========================================
# LOAD DATA
# ==========================================

def load_data():
    print("Memuat road network...")

    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat best route...")

    with open(ROUTE_PATH, "r") as file:
        route_data = json.load(file)

    if route_data["status"] != "success":
        raise ValueError("Best route tidak berhasil dibuat.")

    route_nodes = route_data["route_nodes"]

    if len(route_nodes) < 2:
        raise ValueError("Route harus memiliki minimal 2 nodes.")

    print(f"Individual ID : {route_data['individual_id']}")
    print(f"Total nodes   : {route_data['total_nodes']}")
    print(
        f"Total distance: "
        f"{route_data['total_distance_meters'] / 1000:.2f} km"
    )

    return graph, route_data


# ==========================================
# GET ROUTE COORDINATES
# ==========================================

def get_route_coordinates(graph, route_nodes):
    coordinates = []

    for node_id in route_nodes:
        node_id = int(node_id)

        if node_id not in graph.nodes:
            raise ValueError(
                f"Node {node_id} tidak ditemukan di road network."
            )

        node_data = graph.nodes[node_id]

        # Folium menggunakan format [latitude, longitude]
        latitude = node_data["y"]
        longitude = node_data["x"]

        coordinates.append([
            latitude,
            longitude
        ])

    return coordinates


# ==========================================
# CREATE MAP
# ==========================================

def create_map(route_data, coordinates):
    print("\nMembuat visualisasi peta...")

    middle_index = len(coordinates) // 2
    map_center = coordinates[middle_index]

    route_map = folium.Map(
    location=map_center,
    zoom_start=15,
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="© OpenStreetMap contributors | Tiles style by Humanitarian OpenStreetMap Team, hosted by OpenStreetMap France",
    control_scale=True
    )

    # Menggambar jalur hasil Genetic Algorithm
    folium.PolyLine(
        locations=coordinates,
        color="red",
        weight=5,
        opacity=0.85,
        tooltip="Best Route - Genetic Algorithm"
    ).add_to(route_map)

    # Marker titik awal
    folium.Marker(
        location=coordinates[0],
        popup="Start Point",
        tooltip="Start",
        icon=folium.Icon(
            color="green",
            icon="play",
            prefix="fa"
        )
    ).add_to(route_map)

    # Marker titik akhir
    folium.Marker(
        location=coordinates[-1],
        popup="End Point",
        tooltip="End",
        icon=folium.Icon(
            color="red",
            icon="stop",
            prefix="fa"
        )
    ).add_to(route_map)

    # Menyesuaikan zoom agar seluruh rute terlihat
    min_lat = min(point[0] for point in coordinates)
    max_lat = max(point[0] for point in coordinates)

    min_lon = min(point[1] for point in coordinates)
    max_lon = max(point[1] for point in coordinates)

    route_map.fit_bounds([
        [min_lat, min_lon],
        [max_lat, max_lon]
    ])

    # Informasi rute
    info_html = f"""
    <div style="
        position: fixed;
        bottom: 30px;
        left: 30px;
        z-index: 9999;
        background-color: white;
        padding: 12px;
        border: 1px solid gray;
        border-radius: 6px;
        font-size: 13px;
        ">
        <b>Genetic Algorithm - Best Route</b><br>
        Individual: {route_data['individual_id']}<br>
        Fitness: {route_data.get('fitness', 'See best result')}<br>
        Distance: {route_data['total_distance_meters'] / 1000:.2f} km<br>
        Total Nodes: {route_data['total_nodes']}
    </div>
    """

    route_map.get_root().html.add_child(
        folium.Element(info_html)
    )

    return route_map


# ==========================================
# SAVE MAP
# ==========================================

def save_map(route_map):
    route_map.save(OUTPUT_PATH)

    print("\nVisualisasi berhasil dibuat!")
    print(f"File: {OUTPUT_PATH}")


# ==========================================
# MAIN
# ==========================================

def main():
    print("=" * 50)
    print("BEST ROUTE VISUALIZATION")
    print("=" * 50)

    graph, route_data = load_data()

    coordinates = get_route_coordinates(
        graph,
        route_data["route_nodes"]
    )

    route_map = create_map(
        route_data,
        coordinates
    )

    save_map(route_map)

    print("\nVISUALIZATION COMPLETED")


if __name__ == "__main__":
    main()
