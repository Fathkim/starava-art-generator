
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

FITNESS_PATH = os.path.join(OUTPUT_DIR, "fitness_results.json")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "elite_individuals.json")

ELITE_COUNT = 2


def load_fitness_results():
    with open(FITNESS_PATH, "r") as file:
        data = json.load(file)

    return data["ranking"]


def select_elite(population, elite_count=2):
    sorted_population = sorted(
        population,
        key=lambda individual: individual["fitness"],
        reverse=True
    )

    elite_individuals = sorted_population[:elite_count]

    return elite_individuals


def save_elite(elite_individuals):
    output_data = {
        "elite_count": len(elite_individuals),
        "individuals": elite_individuals
    }

    with open(OUTPUT_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nElite individuals berhasil disimpan!")
    print(f"File: {OUTPUT_PATH}")


def display_elite(elite_individuals):
    print("\n===== ELITISM =====")
    print(f"Elite count: {len(elite_individuals)}")

    for index, individual in enumerate(elite_individuals, start=1):
        print(
            f"Elite {index} | "
            f"Individual {individual['individual_id']} | "
            f"Fitness: {individual['fitness']:.6f} | "
            f"Rank: {individual['rank']}"
        )


def main():
    print("=" * 50)
    print("ELITISM")
    print("=" * 50)

    population = load_fitness_results()

    elite_individuals = select_elite(
        population,
        ELITE_COUNT
    )

    display_elite(elite_individuals)
    save_elite(elite_individuals)

    print("\nELITISM COMPLETED")


if __name__ == "__main__":
    main()
