
import json
from pathlib import Path

import cv2
import numpy as np
import osmnx as ox
import matplotlib.pyplot as plt


# ==========================================
# PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

IMAGE_NAME = "symbol_086"

GRAPH_PATH = BASE_DIR / "outputs" / "road_network.graphml"

ROUTE_PATH = (
    BASE_DIR / "outputs" / "batch_ga_weight_002"
    / IMAGE_NAME / "ga_best_route.json"
)

IMAGE_PATH = (
    BASE_DIR / "dataset" / "silhouettes"
    / f"{IMAGE_NAME}.png"
)

TARGET_POINTS_PATH = (
    BASE_DIR / "dataset" / "processed"
    / "batch_contours" / "points"
    / f"{IMAGE_NAME}_normalized.npy"
)

OUTPUT_PATH = (
    BASE_DIR / "outputs" / "batch_ga_weight_002"
    / IMAGE_NAME / f"{IMAGE_NAME}_shape_comparison.png"
)


# ==========================================
# LOAD DATA
# ==========================================

def load_data():
    print("Memuat road network...")
    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat gambar siluet...")
    image = cv2.imread(str(IMAGE_PATH), cv2.IMREAD_GRAYSCALE)

    if image is None:
        raise FileNotFoundError(IMAGE_PATH)

    print("Memuat target contour...")
    target_points = np.load(TARGET_POINTS_PATH)

    print("Memuat hasil GA...")
    with open(ROUTE_PATH, "r") as file:
        route_data = json.load(file)

    if route_data["status"] != "success":
        raise ValueError("Best route tidak berhasil dibuat.")

    print("Data berhasil dimuat.")

    return graph, image, target_points, route_data


# ==========================================
# NORMALIZE ROUTE
# Menggunakan rumus yang sama dengan
# fitness_evaluator.py
# ==========================================

def normalize_route(graph, route_nodes):

    nodes = ox.graph_to_gdfs(graph, edges=False)

    min_lon = nodes.geometry.x.min()
    max_lon = nodes.geometry.x.max()

    min_lat = nodes.geometry.y.min()
    max_lat = nodes.geometry.y.max()

    coordinates = []

    for node_id in route_nodes:
        node_id = int(node_id)

        if node_id not in graph.nodes:
            raise ValueError(f"Node {node_id} tidak ditemukan.")

        node = graph.nodes[node_id]

        lon = node["x"]
        lat = node["y"]

        x = (lon - min_lon) / (max_lon - min_lon)
        y = (max_lat - lat) / (max_lat - min_lat)

        coordinates.append([x, y])

    return np.array(coordinates, dtype=np.float32)


# ==========================================
# VISUALIZATION
# ==========================================

def create_visualization(image, target_points, route_points, route_data):

    print("Membuat visualisasi perbandingan...")

    fig, axes = plt.subplots(1, 3, figsize=(17, 6))

    # --------------------------------------
    # 1. Original silhouette
    # --------------------------------------

    axes[0].imshow(image, cmap="gray")
    axes[0].set_title("Original Silhouette")
    axes[0].axis("off")

    # --------------------------------------
    # 2. Target contour
    # --------------------------------------

    closed_target = np.vstack([
        target_points,
        target_points[0]
    ])

    axes[1].plot(
        closed_target[:, 0],
        closed_target[:, 1],
        color="black",
        linewidth=2
    )

    axes[1].scatter(
        target_points[:, 0],
        target_points[:, 1],
        color="red",
        s=10
    )

    axes[1].set_title("Target Contour (100 Points)")
    axes[1].set_xlim(0, 1)
    axes[1].set_ylim(1, 0)
    axes[1].set_aspect("equal")

    # --------------------------------------
    # 3. Target vs GA route
    # --------------------------------------

    axes[2].plot(
        closed_target[:, 0],
        closed_target[:, 1],
        color="black",
        linewidth=2,
        label="Target Silhouette"
    )

    axes[2].plot(
        route_points[:, 0],
        route_points[:, 1],
        color="red",
        linewidth=1.3,
        alpha=0.85,
        label="GA Route"
    )

    axes[2].set_title("Target vs Genetic Algorithm")
    axes[2].set_xlim(0, 1)
    axes[2].set_ylim(1, 0)
    axes[2].set_aspect("equal")
    axes[2].legend()

    # --------------------------------------
    # Information
    # --------------------------------------

    fig.suptitle(
        f"{IMAGE_NAME} | "
        f"Fitness: {route_data['fitness']:.6f} | "
        f"Shape Error: {route_data['shape_error']:.6f} | "
        f"Distance: {route_data['total_distance_meters']/1000:.2f} km",
        fontsize=12
    )

    plt.tight_layout()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    plt.savefig(
        OUTPUT_PATH,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    print("\nVisualisasi berhasil dibuat!")
    print(f"File: {OUTPUT_PATH}")


# ==========================================
# MAIN
# ==========================================

def main():

    print("=" * 50)
    print("SHAPE COMPARISON VISUALIZATION")
    print("=" * 50)

    graph, image, target_points, route_data = load_data()

    route_points = normalize_route(
        graph,
        route_data["route_nodes"]
    )

    create_visualization(
        image,
        target_points,
        route_points,
        route_data
    )

    print("\nVISUALIZATION COMPLETED")


if __name__ == "__main__":
    main()
