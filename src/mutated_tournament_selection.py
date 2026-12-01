
import os
import json
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

FITNESS_PATH = os.path.join(
    OUTPUT_DIR,
    "mutated_fitness_results.json"
)

OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "selected_parents_gen2.json"
)

TOURNAMENT_SIZE = 3
NUMBER_OF_PARENTS = 30


def tournament_selection(population, tournament_size=3):
    contestants = random.sample(
        population,
        min(tournament_size, len(population))
    )

    winner = max(
        contestants,
        key=lambda individual: individual["fitness"]
    )

    return winner


def select_parents(
    population,
    number_of_parents=30,
    tournament_size=3
):
    selected_parents = []

    for _ in range(number_of_parents):
        winner = tournament_selection(
            population,
            tournament_size
        )

        selected_parents.append(winner)

    return selected_parents


def load_population():
    with open(FITNESS_PATH, "r") as file:
        data = json.load(file)

    return data["ranking"]


def save_selected_parents(selected_parents):
    output_data = {
        "generation": 2,
        "total_parents": len(selected_parents),
        "tournament_size": TOURNAMENT_SIZE,
        "parents": selected_parents
    }

    with open(OUTPUT_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nSelected parents Gen 2 berhasil disimpan!")
    print(f"File: {OUTPUT_PATH}")


def display_parents(selected_parents):
    print("\n===== TOURNAMENT SELECTION GEN 2 =====")
    print(f"Tournament size : {TOURNAMENT_SIZE}")
    print(f"Jumlah parents  : {len(selected_parents)}")

    print("\n===== SELECTED PARENTS =====")

    for index, parent in enumerate(selected_parents, start=1):
        print(
            f"Parent {index:2d} | "
            f"Individual {parent['individual_id']:2d} | "
            f"Fitness: {parent['fitness']:.6f} | "
            f"Rank: {parent['rank']}"
        )


def main():
    print("=" * 50)
    print("TOURNAMENT SELECTION GEN 2")
    print("=" * 50)

    population = load_population()

    print(f"Population size : {len(population)}")
    print(f"Tournament size : {TOURNAMENT_SIZE}")
    print(f"Parents needed  : {NUMBER_OF_PARENTS}")

    selected_parents = select_parents(
        population,
        NUMBER_OF_PARENTS,
        TOURNAMENT_SIZE
    )

    display_parents(selected_parents)
    save_selected_parents(selected_parents)

    print("\nTOURNAMENT SELECTION GEN 2 COMPLETED")


if __name__ == "__main__":
    main()
