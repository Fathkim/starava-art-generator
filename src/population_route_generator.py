
import os
import json
import networkx as nx
import osmnx as ox

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

GRAPH_PATH = os.path.join(OUTPUT_DIR, "road_network.graphml")
CANDIDATE_PATH = os.path.join(OUTPUT_DIR, "candidate_nodes.json")
POPULATION_PATH = os.path.join(OUTPUT_DIR, "mutated_population.json")

ROUTE_PATH = os.path.join(
    OUTPUT_DIR,
    "mutated_population_routes.json"
)


def load_data():
    print("Memuat road network...")
    graph = ox.load_graphml(GRAPH_PATH)

    print("Memuat candidate nodes...")
    with open(CANDIDATE_PATH, "r") as file:
        candidate_data = json.load(file)

    print("Memuat mutated population...")
    with open(POPULATION_PATH, "r") as file:
        population_data = json.load(file)

    population = population_data["population"]

    print(f"Jumlah target points : {len(candidate_data)}")
    print(f"Jumlah individu     : {len(population)}")

    return graph, candidate_data, population


def get_selected_nodes(chromosome, candidate_data):
    selected_nodes = []

    for point_index, gene in enumerate(chromosome):
        candidates = candidate_data[point_index]["candidates"]
        selected_candidate = candidates[gene]

        node_id = int(selected_candidate["node_id"])
        selected_nodes.append(node_id)

    return selected_nodes


def construct_route(graph, selected_nodes):
    undirected_graph = graph.to_undirected()

    route = []

    for i in range(len(selected_nodes) - 1):
        start_node = selected_nodes[i]
        end_node = selected_nodes[i + 1]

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

            if route:
                route.extend(segment[1:])
            else:
                route.extend(segment)

        except nx.NetworkXNoPath:
            print(f"Tidak ada path: {start_node} -> {end_node}")
            return None

    return route


def calculate_route_length(graph, route):
    undirected_graph = graph.to_undirected()

    total_distance = 0

    for i in range(len(route) - 1):
        start_node = route[i]
        end_node = route[i + 1]

        edge_data = undirected_graph.get_edge_data(
            start_node,
            end_node
        )

        if edge_data is None:
            continue

        shortest_edge = min(
            edge_data.values(),
            key=lambda data: data.get("length", float("inf"))
        )

        total_distance += shortest_edge.get("length", 0)

    return total_distance


def generate_population_routes(
    graph,
    candidate_data,
    population,
    expected_count=None
):
    print("\nMembuat routes dari population...")

    # Mendukung population dalam bentuk list
    # maupun dictionary yang memiliki key "population"
    if isinstance(population, dict):
        population = population["population"]

    generated_routes = []

    for individual in population:
        individual_id = individual["individual_id"]
        chromosome = individual["chromosome"]

        selected_nodes = get_selected_nodes(
            chromosome,
            candidate_data
        )

        route = construct_route(
            graph,
            selected_nodes
        )

        if route is None:
            generated_routes.append({
                "individual_id": individual_id,
                "chromosome": chromosome,
                "selected_nodes": [
                    str(node) for node in selected_nodes
                ],
                "route_nodes": [],
                "total_nodes": 0,
                "total_distance_meters": 0,
                "status": "failed"
            })

            print(f"Individual {individual_id}: FAILED")
            continue

        total_distance = calculate_route_length(
            graph,
            route
        )

        route_data = {
            "individual_id": individual_id,
            "chromosome": chromosome,
            "selected_nodes": [
                str(node) for node in selected_nodes
            ],
            "route_nodes": [
                str(node) for node in route
            ],
            "total_nodes": len(route),
            "total_distance_meters": total_distance,
            "status": "success"
        }

        generated_routes.append(route_data)

        print(
            f"Individual {individual_id}: "
            f"{len(route)} nodes | "
            f"{total_distance / 1000:.2f} km"
        )

    return generated_routes


def validate_routes(generated_routes, expected_count=None):
    print("\n===== ROUTE VALIDATION =====")

    total_routes = len(generated_routes)

    successful_routes = sum(
        1 for route in generated_routes
        if route["status"] == "success"
    )

    failed_routes = total_routes - successful_routes

    count_valid = (
        expected_count is None
        or total_routes == expected_count
    )

    print(f"Total routes      : {total_routes}")
    print(f"Routes berhasil  : {successful_routes}")
    print(f"Routes gagal     : {failed_routes}")

    if expected_count is not None:
        print(f"Expected routes  : {expected_count}")

    if failed_routes == 0 and count_valid:
        print("STATUS: VALID")
        print("Seluruh population berhasil menjadi route.")
        return True

    print("STATUS: PERLU DIPERIKSA")
    return False


def save_routes(generated_routes):
    output_data = {
        "total_individuals": len(generated_routes),
        "successful_routes": sum(
            1 for route in generated_routes
            if route["status"] == "success"
        ),
        "failed_routes": sum(
            1 for route in generated_routes
            if route["status"] == "failed"
        ),
        "routes": generated_routes
    }

    with open(ROUTE_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nPopulation routes berhasil disimpan!")
    print(f"File: {ROUTE_PATH}")


def display_route_summary(generated_routes):
    print("\n===== ROUTE SUMMARY =====")

    for route in generated_routes[:5]:
        if route["status"] == "success":
            print(
                f"Individual {route['individual_id']} | "
                f"Nodes: {route['total_nodes']} | "
                f"Distance: "
                f"{route['total_distance_meters'] / 1000:.2f} km"
            )


def main():
    road_graph, candidate_data, population = load_data()

    generated_routes = generate_population_routes(
        road_graph,
        candidate_data,
        population
    )

    is_valid = validate_routes(generated_routes)

    save_routes(generated_routes)

    display_route_summary(generated_routes)


if __name__ == "__main__":
    main()