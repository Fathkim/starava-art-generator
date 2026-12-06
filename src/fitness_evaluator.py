
import os
import json
import numpy as np
import osmnx as ox

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

GRAPH_PATH = os.path.join(OUTPUT_DIR, "road_network.graphml")
TARGET_PATH = os.path.join(OUTPUT_DIR, "normalized_points.npy")
ROUTES_PATH = os.path.join(OUTPUT_DIR, "population_routes.json")
BASELINE_PATH = os.path.join(OUTPUT_DIR, "baseline_route.json")

OUTPUT_PATH = os.path.join(OUTPUT_DIR, "fitness_results.json")

DISTANCE_WEIGHT = 0.05


def load_data():
    print("Memuat road network...")
    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat target points...")
    target_points = np.load(TARGET_PATH)

    print("Memuat population routes...")
    with open(ROUTES_PATH, "r") as file:
        routes_data = json.load(file)

    print("Memuat baseline route...")
    with open(BASELINE_PATH, "r") as file:
        baseline_data = json.load(file)

    baseline_distance = baseline_data["total_distance_meters"]

    print(f"Target points     : {len(target_points)}")
    print(f"Population routes : {len(routes_data['routes'])}")
    print(f"Baseline distance : {baseline_distance:.2f} meter")

    return graph, target_points, routes_data, baseline_distance


def get_normalization_bounds(graph):
    nodes = ox.graph_to_gdfs(graph, edges=False)

    return {
        "min_lon": nodes.geometry.x.min(),
        "max_lon": nodes.geometry.x.max(),
        "min_lat": nodes.geometry.y.min(),
        "max_lat": nodes.geometry.y.max()
    }


def normalize_coordinates(graph, coordinates, bounds=None):
    if bounds is None:
        bounds = get_normalization_bounds(graph)

    normalized_coordinates = []

    for lon, lat in coordinates:
        x = (lon - bounds["min_lon"]) / (
            bounds["max_lon"] - bounds["min_lon"]
        )

        y = (bounds["max_lat"] - lat) / (
            bounds["max_lat"] - bounds["min_lat"]
        )

        normalized_coordinates.append([x, y])

    return np.array(normalized_coordinates)


def get_route_coordinates(graph, route_nodes):
    coordinates = []

    for node_id in route_nodes:
        node_id = int(node_id)
        node_data = graph.nodes[node_id]

        coordinates.append([
            node_data["x"],
            node_data["y"]
        ])

    return coordinates


def calculate_chamfer_distance(target_points, route_points):
    target_points = np.array(target_points)
    route_points = np.array(route_points)

    differences = target_points[:, None, :] - route_points[None, :, :]

    distances = np.sqrt(
        np.sum(differences ** 2, axis=2)
    )

    target_to_route = np.min(distances, axis=1)
    route_to_target = np.min(distances, axis=0)

    chamfer_distance = (
        np.mean(target_to_route) +
        np.mean(route_to_target)
    ) / 2

    return float(chamfer_distance)


def calculate_fitness(
    shape_error,
    route_distance,
    baseline_distance,
    distance_weight=DISTANCE_WEIGHT
):
    distance_ratio = route_distance / baseline_distance

    fitness = 1 / (
        1 + shape_error + distance_weight * distance_ratio
    )

    return fitness, distance_ratio


def evaluate_population(
    graph,
    target_points,
    routes_data,
    baseline_distance,
    verbose=True,
    distance_weight=DISTANCE_WEIGHT
):
    if isinstance(routes_data, dict):
        routes = routes_data["routes"]
    else:
        routes = routes_data

    if verbose:
        print("\nMengevaluasi fitness seluruh individu...")

    evaluated_individuals = []

    # Bounds dihitung satu kali, bukan untuk setiap individu
    bounds = get_normalization_bounds(graph)

    for route_data in routes:
        if route_data["status"] != "success":
            continue

        individual_id = route_data["individual_id"]
        route_nodes = route_data["route_nodes"]
        route_distance = route_data["total_distance_meters"]

        route_coordinates = get_route_coordinates(
            graph,
            route_nodes
        )

        normalized_route = normalize_coordinates(
            graph,
            route_coordinates,
            bounds
        )

        shape_error = calculate_chamfer_distance(
            target_points,
            normalized_route
        )

        fitness, distance_ratio = calculate_fitness(
        shape_error,
        route_distance,
        baseline_distance,
        distance_weight
    )

        evaluated_individuals.append({
            "individual_id": individual_id,
            "chromosome": route_data["chromosome"],
            "shape_error": shape_error,
            "distance_ratio": distance_ratio,
            "route_distance_meters": route_distance,
            "route_distance_km": route_distance / 1000,
            "fitness": fitness
        })

        if verbose:
            print(
                f"Individual {individual_id:2d} | "
                f"Shape Error: {shape_error:.6f} | "
                f"Distance: {route_distance / 1000:.2f} km | "
                f"Fitness: {fitness:.6f}"
            )

    evaluated_individuals.sort(
        key=lambda individual: individual["fitness"],
        reverse=True
    )

    for rank, individual in enumerate(evaluated_individuals, start=1):
        individual["rank"] = rank

    return evaluated_individuals


def save_results(evaluated_individuals):
    output_data = {
        "total_evaluated": len(evaluated_individuals),
        "distance_weight": DISTANCE_WEIGHT,
        "ranking": evaluated_individuals
    }

    with open(OUTPUT_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nFitness results berhasil disimpan!")
    print(f"File: {OUTPUT_PATH}")


def display_ranking(evaluated_individuals):
    print("\n===== FITNESS RANKING =====")

    for individual in evaluated_individuals[:10]:
        print(
            f"Rank {individual['rank']:2d} | "
            f"Individual {individual['individual_id']:2d} | "
            f"Fitness: {individual['fitness']:.6f} | "
            f"Shape Error: {individual['shape_error']:.6f} | "
            f"Distance: {individual['route_distance_km']:.2f} km"
        )

    if not evaluated_individuals:
        print("Tidak ada individu yang berhasil dievaluasi.")
        return

    best = evaluated_individuals[0]

    print("\n===== BEST INDIVIDUAL =====")
    print(f"Individual ID : {best['individual_id']}")
    print(f"Fitness      : {best['fitness']:.6f}")
    print(f"Shape Error  : {best['shape_error']:.6f}")
    print(f"Distance    : {best['route_distance_km']:.2f} km")


if __name__ == "__main__":
    graph, target_points, routes_data, baseline_distance = load_data()

    evaluated_individuals = evaluate_population(
        graph,
        target_points,
        routes_data,
        baseline_distance
    )

    save_results(evaluated_individuals)

    display_ranking(evaluated_individuals)
