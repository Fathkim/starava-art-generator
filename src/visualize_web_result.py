
import sys
from pathlib import Path

import cv2
import json
import numpy as np
import osmnx as ox
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parent.parent

GRAPH_PATH = BASE_DIR / "outputs" / "road_network.graphml"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
RESULT_DIR = BASE_DIR / "outputs" / "web_results"


def main():

    if len(sys.argv) != 2:
        raise ValueError(
            "Gunakan: python src/visualize_web_result.py JOB_ID"
        )

    job_id = sys.argv[1]

    job_dir = RESULT_DIR / job_id

    route_path = job_dir / "ga_best_route.json"
    target_path = job_dir / "target_points.npy"

    image_files = list(UPLOAD_DIR.glob(f"{job_id}.*"))

    if not image_files:
        raise FileNotFoundError("Gambar upload tidak ditemukan.")

    if not route_path.exists():
        raise FileNotFoundError("Best route tidak ditemukan.")

    if not target_path.exists():
        raise FileNotFoundError("Target points tidak ditemukan.")

    image_path = image_files[0]

    print("Memuat road network...")
    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat gambar custom...")
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)

    if image is None:
        raise ValueError("Gambar tidak dapat dibaca.")

    print("Memuat target points...")
    target_points = np.load(target_path)

    print("Memuat best route...")
    with open(route_path, "r") as file:
        route_data = json.load(file)

    # Normalisasi koordinat rute
    nodes = ox.graph_to_gdfs(graph, edges=False)

    min_lon = nodes.geometry.x.min()
    max_lon = nodes.geometry.x.max()
    min_lat = nodes.geometry.y.min()
    max_lat = nodes.geometry.y.max()

    route_points = []

    for node_id in route_data["route_nodes"]:

        node = graph.nodes[int(node_id)]

        x = (node["x"] - min_lon) / (max_lon - min_lon)
        y = (max_lat - node["y"]) / (max_lat - min_lat)

        route_points.append([x, y])

    route_points = np.array(route_points)

    # Visualisasi
    fig, axes = plt.subplots(1, 3, figsize=(17, 6))

    axes[0].imshow(image, cmap="gray")
    axes[0].set_title("Original Uploaded Image")
    axes[0].axis("off")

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
        label="GA Route"
    )

    axes[2].set_title("Target vs Genetic Algorithm")
    axes[2].set_xlim(0, 1)
    axes[2].set_ylim(1, 0)
    axes[2].set_aspect("equal")
    axes[2].legend()

    fig.suptitle(
        f"Custom Image | "
        f"Fitness: {route_data['fitness']:.6f} | "
        f"Shape Error: {route_data['shape_error']:.6f} | "
        f"Distance: {route_data['total_distance_meters']/1000:.2f} km"
    )

    plt.tight_layout()

    output_path = job_dir / "shape_comparison.png"

    plt.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    print("\nVisualisasi berhasil dibuat!")
    print("Output:", output_path)


if __name__ == "__main__":
    main()
