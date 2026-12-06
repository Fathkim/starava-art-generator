import argparse
import csv
import json
import random
import traceback
from pathlib import Path

import numpy as np
import osmnx as ox

from map_points_to_roads import map_points_to_coordinates
from candidate_nodes import generate_candidate_nodes
from route_generator import generate_route, calculate_route_length
from initial_population import generate_initial_population
from crossover import generate_offspring
from mutation import mutate_population
from population_route_generator import generate_population_routes
from fitness_evaluator import evaluate_population
from elitism import select_elite


# ============================================================
# KONFIGURASI
# ============================================================
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

GRAPH_PATH = OUTPUT_DIR / "road_network.graphml"
BATCH_POINTS_DIR = BASE_DIR / "dataset" / "processed" / "batch_contours" / "points"
BATCH_OUTPUT_DIR = OUTPUT_DIR / "batch_ga_weight_002"

POPULATION_SIZE = 30
ELITE_COUNT = 2
GENERATIONS = 100
TOURNAMENT_SIZE = 3
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.01
RANDOM_SEED = 42
DISTANCE_WEIGHT = 0.02

SUMMARY_CSV_PATH = BATCH_OUTPUT_DIR / "batch_summary.csv"
SUMMARY_JSON_PATH = BATCH_OUTPUT_DIR / "batch_summary.json"


# ============================================================
# HELPER
# ============================================================
def save_json(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def extract_list(data, possible_keys, label):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in possible_keys:
            value = data.get(key)
            if isinstance(value, list):
                return value

    raise ValueError(f"Format {label} tidak dikenali.")


def assign_individual_ids(population):
    assigned = []
    for index, individual in enumerate(population):
        if isinstance(individual, list):
            chromosome = individual
            extra = {}
        elif isinstance(individual, dict):
            chromosome = individual.get("chromosome")
            extra = {
                key: value
                for key, value in individual.items()
                if key not in {"individual_id", "chromosome"}
            }
        else:
            raise ValueError(f"Format individu ke-{index} tidak valid.")

        if not isinstance(chromosome, list):
            chromosome = list(chromosome)

        assigned.append({
            **extra,
            "individual_id": index,
            "chromosome": list(chromosome)
        })

    return assigned


def write_summary(rows):
    BATCH_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    columns = [
        "image",
        "status",
        "generation_found",
        "best_fitness",
        "best_shape_error",
        "baseline_distance_meters",
        "best_route_distance_meters",
        "best_route_distance_km",
        "error"
    ]

    with SUMMARY_CSV_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    save_json({
        "configuration": {
            "population_size": POPULATION_SIZE,
            "elite_count": ELITE_COUNT,
            "generations": GENERATIONS,
            "tournament_size": TOURNAMENT_SIZE,
            "crossover_rate": CROSSOVER_RATE,
            "mutation_rate": MUTATION_RATE,
            "distance_weight": DISTANCE_WEIGHT,
            "random_seed": RANDOM_SEED
        },
        "total_images": len(rows),
        "successful_images": sum(row["status"] == "success" for row in rows),
        "failed_images": sum(row["status"] == "failed" for row in rows),
        "results": rows
    }, SUMMARY_JSON_PATH)


def run_tournament_selection(ranking, parent_count):
    if not ranking:
        raise ValueError("Ranking kosong; parent tidak dapat dipilih.")

    selected = []
    tournament_size = min(TOURNAMENT_SIZE, len(ranking))

    for _ in range(parent_count):
        contestants = random.sample(ranking, tournament_size)
        winner = max(contestants, key=lambda item: item["fitness"])
        selected.append({
            "individual_id": winner["individual_id"],
            "chromosome": list(winner["chromosome"]),
            "fitness": winner["fitness"]
        })

    return selected


def create_next_generation(ranking):
    elites_data = select_elite(ranking, ELITE_COUNT)
    elites = [
        {
            "chromosome": list(item["chromosome"]),
            "origin": "elite"
        }
        for item in elites_data
    ]

    selected_parents = run_tournament_selection(ranking, POPULATION_SIZE)
    offspring_count = POPULATION_SIZE - ELITE_COUNT

    offspring_data = generate_offspring(
        selected_parents,
        crossover_rate=CROSSOVER_RATE,
        offspring_count=offspring_count
    )
    offspring = extract_list(
        offspring_data,
        ["offspring", "offspring_population", "population", "individuals"],
        "offspring"
    )

    if len(offspring) != offspring_count:
        raise RuntimeError(
            f"Crossover menghasilkan {len(offspring)} offspring; "
            f"seharusnya {offspring_count}."
        )

    mutated_data = mutate_population(
        offspring,
        mutation_rate=MUTATION_RATE
    )
    if mutated_data is None:
        mutated_offspring = offspring
    else:
        mutated_offspring = extract_list(
            mutated_data,
            ["mutated_population", "population", "offspring", "individuals"],
            "mutated population"
        )

    if len(mutated_offspring) != offspring_count:
        raise RuntimeError(
            f"Mutation menghasilkan {len(mutated_offspring)} individu; "
            f"seharusnya {offspring_count}."
        )

    next_population = elites + [
        {
            "chromosome": list(individual["chromosome"]),
            "origin": "offspring"
        }
        for individual in mutated_offspring
    ]

    next_population = assign_individual_ids(next_population)
    if len(next_population) != POPULATION_SIZE:
        raise RuntimeError("Ukuran populasi generasi berikutnya tidak sesuai.")

    return next_population


# ============================================================
# GA UNTUK SATU SILHOUETTE
# ============================================================
def run_ga_for_image(
    graph,
    target_points,
    candidate_data,
    baseline_distance,
    image_name,
    image_index,
    output_root=None,
    generations=GENERATIONS,
    progress_callback=None
):
    if output_root is None:
        output_root = BATCH_OUTPUT_DIR
    else:
        output_root = Path(output_root)

    image_output_dir = output_root / image_name
    image_output_dir.mkdir(parents=True, exist_ok=True)

    # Setiap gambar mendapat seed berbeda agar proses evolusinya tidak identik.
    image_seed = RANDOM_SEED + image_index
    random.seed(image_seed)
    np.random.seed(image_seed)

    # Seed setiap gambar dibuat berbeda dan tetap reproducible.
    initial_chromosomes = generate_initial_population(
    candidate_data,
    seed=image_seed
    )
    random.seed(image_seed)
    np.random.seed(image_seed)

    population = assign_individual_ids(initial_chromosomes)
    if len(population) != POPULATION_SIZE:
        raise ValueError(
            f"Initial population berjumlah {len(population)}, "
            f"seharusnya {POPULATION_SIZE}."
        )

    history = []
    global_best = None
    global_best_route = None
    generation_found = None

    for generation in range(generations):
        print(f"\n[{image_name}] Generasi {generation + 1}/{generations}")

        routes_data = generate_population_routes(
            graph,
            candidate_data,
            population,
            expected_count=POPULATION_SIZE
        )
        routes = extract_list(routes_data, ["routes"], "population routes")

        ranking = evaluate_population(
        graph,
        target_points,
        routes_data,
        baseline_distance,
        verbose=False,
        distance_weight=DISTANCE_WEIGHT
        )

        if not ranking:
            raise RuntimeError("Tidak ada individu yang berhasil dievaluasi.")
        if len(ranking) != POPULATION_SIZE:
            raise RuntimeError(
                f"Hanya {len(ranking)}/{POPULATION_SIZE} individu yang berhasil dievaluasi."
            )

        best = ranking[0]
        average_fitness = sum(item["fitness"] for item in ranking) / len(ranking)

        history.append({
            "generation": generation,
            "evaluated_count": len(ranking),
            "best_individual_id": best["individual_id"],
            "best_fitness": best["fitness"],
            "best_shape_error": best["shape_error"],
            "best_route_distance_meters": best["route_distance_meters"],
            "average_fitness": average_fitness
        })

        if global_best is None or best["fitness"] > global_best["fitness"]:
            global_best = dict(best)
            generation_found = generation
            route_by_id = {
                route["individual_id"]: route
                for route in routes
                if route.get("status") == "success"
            }
            global_best_route = route_by_id.get(best["individual_id"])

        print(
            f"Best fitness: {best['fitness']:.6f} | "
            f"Shape error: {best['shape_error']:.6f} | "
            f"Distance: {best['route_distance_km']:.2f} km | "
            f"Average: {average_fitness:.6f}"
        )

        if progress_callback is not None:
            progress_callback(
                generation + 1,
                generations,
                {
                    "best_fitness": best["fitness"],
                    "shape_error": best["shape_error"],
                    "distance_km": best["route_distance_km"]
                }
            )

        if generation < generations - 1:
            population = create_next_generation(ranking)

    if global_best is None or global_best_route is None:
        raise RuntimeError("Best individual atau best route tidak ditemukan.")

    route_result = dict(global_best_route)
    route_result["fitness"] = global_best["fitness"]
    route_result["shape_error"] = global_best["shape_error"]
    route_result["generation_found"] = generation_found

    save_json({
        "image": image_name,
        "generation_found": generation_found,
        "individual": global_best
    }, image_output_dir / "ga_best_result.json")

    save_json(route_result, image_output_dir / "ga_best_route.json")

    save_json({
        "image": image_name,
        "configuration": {
            "population_size": POPULATION_SIZE,
            "elite_count": ELITE_COUNT,
            "generations": generations,
            "tournament_size": TOURNAMENT_SIZE,
            "crossover_rate": CROSSOVER_RATE,
            "mutation_rate": MUTATION_RATE,
            "distance_weight": DISTANCE_WEIGHT,
            "random_seed": image_seed
        },
        "baseline_distance_meters": baseline_distance,
        "history": history
    }, image_output_dir / "ga_history.json")

    return {
        "image": image_name,
        "status": "success",
        "generation_found": generation_found,
        "best_fitness": global_best["fitness"],
        "best_shape_error": global_best["shape_error"],
        "baseline_distance_meters": baseline_distance,
        "best_route_distance_meters": global_best["route_distance_meters"],
        "best_route_distance_km": global_best["route_distance_km"],
        "error": ""
    }


# ============================================================
# BATCH RUNNER
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="Menjalankan Genetic Algorithm untuk dataset silhouette."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Batasi jumlah gambar untuk uji coba; tanpa argumen akan memproses semua gambar."
    )
    args = parser.parse_args()

    if args.limit is not None and args.limit < 1:
        parser.error("--limit harus minimal 1.")

    if not GRAPH_PATH.exists():
        raise FileNotFoundError(f"Road network tidak ditemukan: {GRAPH_PATH}")
    if not BATCH_POINTS_DIR.exists():
        raise FileNotFoundError(f"Folder contour points tidak ditemukan: {BATCH_POINTS_DIR}")

    point_files = sorted(BATCH_POINTS_DIR.glob("*_normalized.npy"))
    if not point_files:
        raise FileNotFoundError("Tidak ditemukan file *_normalized.npy dalam dataset.")

    if args.limit is not None:
        point_files = point_files[:args.limit]

    BATCH_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 64)
    print("STARAVA ART GENERATOR - BATCH GENETIC ALGORITHM")
    print("=" * 64)
    print(f"Jumlah gambar diproses : {len(point_files)}")
    print(f"Population size        : {POPULATION_SIZE}")
    print(f"Generations             : {GENERATIONS}")
    print(f"Output                  : {BATCH_OUTPUT_DIR}")

    print("\nMemuat road network satu kali...")
    graph = ox.load_graphml(GRAPH_PATH)
    print(f"Road network: {len(graph.nodes)} nodes, {len(graph.edges)} edges")

    summary_rows = []

    for image_index, points_path in enumerate(point_files):
        image_name = points_path.name.replace("_normalized.npy", "")
        print("\n" + "#" * 64)
        print(f"GAMBAR {image_index + 1}/{len(point_files)}: {image_name}")
        print("#" * 64)

        try:
            target_points = np.load(points_path)
            if target_points.ndim != 2 or target_points.shape[1] != 2:
                raise ValueError(
                    f"Format contour points tidak valid: shape {target_points.shape}; "
                    "seharusnya (jumlah_titik, 2)."
                )
            if len(target_points) < 3 or not np.isfinite(target_points).all():
                raise ValueError("Contour points kosong, terlalu sedikit, atau berisi nilai tidak valid.")

            print(f"Contour points: {len(target_points)}")

            print("\nMemetakan contour points ke road network...")
            mapped_points = map_points_to_coordinates(graph, target_points)
            if len(mapped_points) != len(target_points):
                raise RuntimeError("Jumlah mapped points tidak sama dengan target points.")

            print("Membuat candidate nodes...")
            candidate_data = generate_candidate_nodes(graph, target_points)
            if len(candidate_data) != len(target_points):
                raise RuntimeError("Jumlah candidate data tidak sama dengan target points.")
            if any(not item.get("candidates") for item in candidate_data):
                raise RuntimeError("Ada target point yang tidak memiliki kandidat road node.")

            print("Membuat baseline route...")
            baseline_route = generate_route(graph, mapped_points)
            if len(baseline_route) < 2:
                raise RuntimeError("Baseline route tidak valid atau terlalu pendek.")
            baseline_distance = calculate_route_length(graph, baseline_route)
            if baseline_distance <= 0:
                raise RuntimeError("Baseline distance harus lebih besar dari 0.")

            print(f"Baseline distance: {baseline_distance / 1000:.2f} km")

            result = run_ga_for_image(
                graph=graph,
                target_points=target_points,
                candidate_data=candidate_data,
                baseline_distance=baseline_distance,
                image_name=image_name,
                image_index=image_index
            )

        except Exception as error:
            result = {
                "image": image_name,
                "status": "failed",
                "generation_found": "",
                "best_fitness": "",
                "best_shape_error": "",
                "baseline_distance_meters": "",
                "best_route_distance_meters": "",
                "best_route_distance_km": "",
                "error": f"{type(error).__name__}: {error}"
            }
            error_path = BATCH_OUTPUT_DIR / image_name / "error.txt"
            error_path.parent.mkdir(parents=True, exist_ok=True)
            error_path.write_text(traceback.format_exc(), encoding="utf-8")
            print(f"[GAGAL] {image_name}: {result['error']}")

        summary_rows.append(result)
        write_summary(summary_rows)
        print(f"Status {image_name}: {result['status']}")

    successful = [row for row in summary_rows if row["status"] == "success"]
    failed = [row for row in summary_rows if row["status"] == "failed"]

    print("\n" + "=" * 64)
    print("BATCH GENETIC ALGORITHM SELESAI")
    print("=" * 64)
    print(f"Total diproses : {len(summary_rows)}")
    print(f"Berhasil       : {len(successful)}")
    print(f"Gagal          : {len(failed)}")
    print(f"Summary CSV    : {SUMMARY_CSV_PATH}")
    print(f"Summary JSON   : {SUMMARY_JSON_PATH}")

    if successful:
        average_best_fitness = sum(row["best_fitness"] for row in successful) / len(successful)
        print(f"Rata-rata best fitness: {average_best_fitness:.6f}")


if __name__ == "__main__":
    main()
