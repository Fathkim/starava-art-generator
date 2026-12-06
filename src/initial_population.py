import os
import json
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

CANDIDATE_PATH = os.path.join(OUTPUT_DIR, "candidate_nodes.json")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "initial_population.json")

POPULATION_SIZE = 30
RANDOM_SEED = 42


def load_candidate_nodes():
    print("Memuat candidate nodes...")

    with open(CANDIDATE_PATH, "r") as file:
        candidate_data = json.load(file)

    print(f"Target points: {len(candidate_data)}")

    return candidate_data


def generate_initial_population(candidate_data, seed=RANDOM_SEED):
    print("\nMembuat initial population...")

    random.seed(seed)

    chromosome_length = len(candidate_data)
    population = []

    # Individu pertama menggunakan kandidat terdekat
    nearest_chromosome = [0] * chromosome_length
    population.append(nearest_chromosome)

    # Membuat individu lainnya secara random
    for _ in range(POPULATION_SIZE - 1):
        chromosome = []

        for point in candidate_data:
            number_of_candidates = len(point["candidates"])

            gene = random.randint(0, number_of_candidates - 1)
            chromosome.append(gene)

        population.append(chromosome)

    return population


def validate_population(population, candidate_data):
    print("\nMemvalidasi initial population...")

    valid_individuals = 0

    for chromosome in population:
        if len(chromosome) != len(candidate_data):
            continue

        chromosome_valid = True

        for index, gene in enumerate(chromosome):
            number_of_candidates = len(
                candidate_data[index]["candidates"]
            )

            if gene < 0 or gene >= number_of_candidates:
                chromosome_valid = False
                break

        if chromosome_valid:
            valid_individuals += 1

    print(f"Total population      : {len(population)}")
    print(f"Chromosome valid      : {valid_individuals}")
    print(f"Panjang chromosome    : {len(population[0])}")

    if valid_individuals == len(population):
        print("STATUS: VALID")
        return True

    print("STATUS: INVALID")
    return False


def save_population(population, candidate_data):
    population_data = []

    for individual_index, chromosome in enumerate(population):
        selected_nodes = []

        for point_index, gene in enumerate(chromosome):
            selected_candidate = candidate_data[point_index]["candidates"][gene]

            selected_nodes.append({
                "point_index": point_index,
                "gene": gene,
                "node_id": selected_candidate["node_id"],
                "distance_meters": selected_candidate["distance_meters"]
            })

        population_data.append({
            "individual_id": individual_index,
            "chromosome": chromosome,
            "selected_nodes": selected_nodes
        })

    output_data = {
        "population_size": len(population),
        "chromosome_length": len(population[0]),
        "random_seed": RANDOM_SEED,
        "population": population_data
    }

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(OUTPUT_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nInitial population berhasil disimpan!")
    print(f"File: {OUTPUT_PATH}")


def display_population(population):
    print("\n===== INITIAL POPULATION =====")

    for index, chromosome in enumerate(population[:5]):
        print(f"\nIndividual {index}")
        print(f"Chromosome length: {len(chromosome)}")
        print(f"Chromosome: {chromosome[:15]} ...")


if __name__ == "__main__":
    candidate_data = load_candidate_nodes()

    population = generate_initial_population(candidate_data)

    is_valid = validate_population(
        population,
        candidate_data
    )

    if is_valid:
        save_population(population, candidate_data)
        display_population(population)