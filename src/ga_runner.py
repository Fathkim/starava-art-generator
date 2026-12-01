import os
import json
import random
import numpy as np
import osmnx as ox

from crossover import generate_offspring
from mutation import mutate_population
from population_route_generator import generate_population_routes
from fitness_evaluator import evaluate_population, DISTANCE_WEIGHT
from elitism import select_elite


# ============================================================
# KONFIGURASI GENETIC ALGORITHM
# ============================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

GRAPH_PATH = os.path.join(OUTPUT_DIR, "road_network.graphml")
TARGET_PATH = os.path.join(OUTPUT_DIR, "normalized_points.npy")
CANDIDATE_PATH = os.path.join(OUTPUT_DIR, "candidate_nodes.json")
BASELINE_PATH = os.path.join(OUTPUT_DIR, "baseline_route.json")
INITIAL_POPULATION_PATH = os.path.join(OUTPUT_DIR, "initial_population.json")

HISTORY_PATH = os.path.join(OUTPUT_DIR, "ga_history.json")
BEST_RESULT_PATH = os.path.join(OUTPUT_DIR, "ga_best_result.json")
BEST_ROUTE_PATH = os.path.join(OUTPUT_DIR, "ga_best_route.json")

POPULATION_SIZE = 30
ELITE_COUNT = 2
GENERATIONS = 10
TOURNAMENT_SIZE = 3
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.01
RANDOM_SEED = 42


# ============================================================
# HELPER FUNCTIONS
# ============================================================
def load_json(path):
    with open(path, "r") as file:
        return json.load(file)


def extract_population(data, possible_keys):
    """Mengambil list individu dari list atau dictionary hasil modul."""
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in possible_keys:
            if key in data and isinstance(data[key], list):
                return data[key]

    raise ValueError(
        "Format population tidak dikenali. "
        f"Key yang dicari: {possible_keys}"
    )


def assign_individual_ids(population, start_id=0):
    """Menjaga ID unik dan berurutan untuk setiap generasi."""
    assigned_population = []

    for index, individual in enumerate(population):
        if "chromosome" not in individual:
            raise ValueError(f"Individu ke-{index} tidak memiliki chromosome.")

        assigned_individual = dict(individual)
        assigned_individual["individual_id"] = start_id + index
        assigned_population.append(assigned_individual)

    return assigned_population


def load_project_data():
    print("Memuat data project...")

    required_paths = [
        GRAPH_PATH,
        TARGET_PATH,
        CANDIDATE_PATH,
        BASELINE_PATH,
        INITIAL_POPULATION_PATH
    ]

    for path in required_paths:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File tidak ditemukan: {path}")

    graph = ox.load_graphml(GRAPH_PATH)
    target_points = np.load(TARGET_PATH)
    candidate_data = load_json(CANDIDATE_PATH)
    baseline_data = load_json(BASELINE_PATH)
    initial_data = load_json(INITIAL_POPULATION_PATH)

    initial_population = extract_population(
        initial_data,
        ["population", "individuals"]
    )
    initial_population = assign_individual_ids(initial_population)

    if len(initial_population) != POPULATION_SIZE:
        raise ValueError(
            f"Initial population harus {POPULATION_SIZE}, "
            f"tetapi ditemukan {len(initial_population)}."
        )

    baseline_distance = baseline_data["total_distance_meters"]

    if baseline_distance <= 0:
        raise ValueError("Baseline distance harus lebih besar dari 0.")

    print(f"Population size   : {len(initial_population)}")
    print(f"Target points     : {len(target_points)}")
    print(f"Baseline distance : {baseline_distance:.2f} meter")

    return (
        graph,
        target_points,
        candidate_data,
        baseline_distance,
        initial_population
    )


def run_tournament_selection(ranking, parent_count, tournament_size):
    """Tournament selection dengan replacement."""
    if not ranking:
        raise ValueError("Ranking kosong. Tidak ada parent yang bisa dipilih.")

    selected_parents = []
    actual_tournament_size = min(tournament_size, len(ranking))

    for _ in range(parent_count):
        contestants = random.sample(ranking, actual_tournament_size)
        winner = max(contestants, key=lambda individual: individual["fitness"])

        # Salin chromosome agar proses crossover tidak mengubah ranking asli.
        selected_parents.append({
            "individual_id": winner["individual_id"],
            "chromosome": list(winner["chromosome"]),
            "fitness": winner["fitness"]
        })

    return selected_parents


def get_routes_list(routes_data):
    return extract_population(routes_data, ["routes"])


def save_json(data, path):
    with open(path, "w") as file:
        json.dump(data, file, indent=4)


# ============================================================
# GA RUNNER
# ============================================================
def run_genetic_algorithm():
    random.seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)

    print("=" * 60)
    print("STARAVA ART GENERATOR - GENETIC ALGORITHM")
    print("=" * 60)
    print(f"Population size : {POPULATION_SIZE}")
    print(f"Generations     : {GENERATIONS}")
    print(f"Elite count     : {ELITE_COUNT}")
    print(f"Crossover rate  : {CROSSOVER_RATE}")
    print(f"Mutation rate   : {MUTATION_RATE}")

    (
        graph,
        target_points,
        candidate_data,
        baseline_distance,
        population
    ) = load_project_data()

    history = []
    global_best = None
    global_best_route = None

    for generation in range(GENERATIONS):
        print("\n" + "=" * 60)
        print(f"GENERASI {generation}")
        print("=" * 60)

        # 1. Generate route untuk seluruh individu.
        routes_data = generate_population_routes(
            graph,
            candidate_data,
            population,
            expected_count=POPULATION_SIZE
        )

        routes = get_routes_list(routes_data)

        # 2. Evaluasi fitness.
        ranking = evaluate_population(
            graph,
            target_points,
            routes_data,
            baseline_distance,
            verbose=False
        )

        if not ranking:
            raise RuntimeError(
                f"Tidak ada individu yang berhasil dievaluasi pada generasi {generation}."
            )

        if len(ranking) != POPULATION_SIZE:
            print(
                f"Peringatan: hanya {len(ranking)} dari "
                f"{POPULATION_SIZE} individu berhasil dievaluasi."
            )

        best = ranking[0]
        average_fitness = sum(item["fitness"] for item in ranking) / len(ranking)

        print(f"Individu berhasil : {len(ranking)}/{POPULATION_SIZE}")
        print(f"Best fitness      : {best['fitness']:.6f}")
        print(f"Best shape error  : {best['shape_error']:.6f}")
        print(f"Best route        : {best['route_distance_km']:.2f} km")
        print(f"Average fitness   : {average_fitness:.6f}")

        generation_result = {
            "generation": generation,
            "evaluated_count": len(ranking),
            "best_individual_id": best["individual_id"],
            "best_fitness": best["fitness"],
            "best_shape_error": best["shape_error"],
            "best_route_distance_meters": best["route_distance_meters"],
            "average_fitness": average_fitness
        }
        history.append(generation_result)

        # 3. Simpan best sepanjang seluruh generasi.
        if global_best is None or best["fitness"] > global_best["fitness"]:
            global_best = dict(best)

            route_by_id = {
                route["individual_id"]: route
                for route in routes
                if route.get("status") == "success"
            }
            global_best_route = route_by_id.get(best["individual_id"])

            save_json({
                "generation_found": generation,
                "individual": global_best
            }, BEST_RESULT_PATH)

            if global_best_route is not None:
                save_json(global_best_route, BEST_ROUTE_PATH)

        # Generasi terakhir tidak perlu membuat offspring lagi.
        if generation == GENERATIONS - 1:
            break

        # 4. Elitism: ambil dua chromosome terbaik.
        elite_individuals = select_elite(ranking, ELITE_COUNT)
        elites = []

        for elite in elite_individuals:
            elites.append({
                "chromosome": list(elite["chromosome"]),
                "origin": "elite"
            })

        # 5. Tournament selection: pilih parent untuk crossover.
        selected_parents = run_tournament_selection(
            ranking,
            parent_count=POPULATION_SIZE,
            tournament_size=TOURNAMENT_SIZE
        )

        # 6. Crossover: hasilkan 28 offspring.
        offspring_count = POPULATION_SIZE - ELITE_COUNT
        offspring = generate_offspring(
            selected_parents,
            crossover_rate=CROSSOVER_RATE,
            offspring_count=offspring_count
        )
        offspring = extract_population(
            offspring,
            ["offspring", "offspring_population", "population", "individuals"]
        )

        if len(offspring) != offspring_count:
            raise RuntimeError(
                f"Crossover menghasilkan {len(offspring)} offspring, "
                f"seharusnya {offspring_count}."
            )

        # 7. Mutation pada offspring.
        mutated_offspring = mutate_population(
            offspring,
            mutation_rate=MUTATION_RATE
        )

        if mutated_offspring is None:
            mutated_offspring = offspring
        else:
            mutated_offspring = extract_population(
                mutated_offspring,
                ["mutated_population", "population", "offspring", "individuals"]
            )

        if len(mutated_offspring) != offspring_count:
            raise RuntimeError(
                f"Mutation menghasilkan {len(mutated_offspring)} individu, "
                f"seharusnya {offspring_count}."
            )

        # 8. Gabungkan elite + offspring menjadi populasi generasi berikutnya.
        next_population = elites + [
            {
                "chromosome": list(individual["chromosome"]),
                "origin": "offspring"
            }
            for individual in mutated_offspring
        ]

        population = assign_individual_ids(next_population)

        if len(population) != POPULATION_SIZE:
            raise RuntimeError(
                f"Populasi generasi berikutnya berjumlah {len(population)}, "
                f"seharusnya {POPULATION_SIZE}."
            )

        print(
            f"Generasi berikutnya siap: {len(elites)} elite + "
            f"{len(mutated_offspring)} offspring = {len(population)} individu"
        )

        # Simpan checkpoint history setelah setiap generasi.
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
            "history": history
        }, HISTORY_PATH)

    # Simpan kembali history setelah generasi terakhir.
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
        "history": history
    }, HISTORY_PATH)

    print("\n" + "=" * 60)
    print("GENETIC ALGORITHM SELESAI")
    print("=" * 60)

    if global_best is not None:
        print(f"Generation found : {load_json(BEST_RESULT_PATH)['generation_found']}")
        print(f"Best fitness     : {global_best['fitness']:.6f}")
        print(f"Shape error      : {global_best['shape_error']:.6f}")
        print(f"Route distance   : {global_best['route_distance_km']:.2f} km")
        print(f"Best result      : {BEST_RESULT_PATH}")
        print(f"Best route       : {BEST_ROUTE_PATH}")

    print(f"GA history       : {HISTORY_PATH}")


if __name__ == "__main__":
    run_genetic_algorithm()
