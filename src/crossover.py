
import os
import json
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

PARENTS_PATH = os.path.join(OUTPUT_DIR, "selected_parents.json")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "offspring.json")

CROSSOVER_RATE = 0.8
CHROMOSOME_LENGTH = 108
GENE_MIN = 0
GENE_MAX = 4


def one_point_crossover(parent1, parent2, crossover_rate=0.8):
    chromosome1 = parent1["chromosome"]
    chromosome2 = parent2["chromosome"]

    if random.random() < crossover_rate:
        crossover_point = random.randint(
            1,
            len(chromosome1) - 1
        )

        offspring1 = (
            chromosome1[:crossover_point]
            + chromosome2[crossover_point:]
        )

        offspring2 = (
            chromosome2[:crossover_point]
            + chromosome1[crossover_point:]
        )

        return offspring1, offspring2, crossover_point

    return chromosome1.copy(), chromosome2.copy(), None


def generate_offspring(
    selected_parents,
    crossover_rate=0.8,
    offspring_count=None
):
    offspring = []

    if offspring_count is None:
        offspring_count = len(selected_parents)

    if offspring_count <= 0:
        return offspring

    if len(selected_parents) < 2:
        raise ValueError("Minimal membutuhkan 2 parents.")

    if offspring_count > len(selected_parents):
        raise ValueError(
            "Jumlah offspring tidak boleh melebihi jumlah parents."
        )

    for i in range(0, offspring_count, 2):
        parent1 = selected_parents[i]
        parent2 = selected_parents[i + 1]

        chromosome1, chromosome2, crossover_point = (
            one_point_crossover(
                parent1,
                parent2,
                crossover_rate
            )
        )

        offspring1 = {
            "individual_id": len(offspring),
            "parent1_id": parent1["individual_id"],
            "parent2_id": parent2["individual_id"],
            "crossover_point": crossover_point,
            "chromosome": chromosome1
        }

        offspring.append(offspring1)

        if len(offspring) < offspring_count:
            offspring2 = {
                "individual_id": len(offspring),
                "parent1_id": parent1["individual_id"],
                "parent2_id": parent2["individual_id"],
                "crossover_point": crossover_point,
                "chromosome": chromosome2
            }

            offspring.append(offspring2)

    return offspring


def validate_offspring(offspring, expected_count=None):
    print("\n===== OFFSPRING VALIDATION =====")

    valid_count = 0

    for individual in offspring:
        chromosome = individual["chromosome"]

        valid_length = len(chromosome) == CHROMOSOME_LENGTH

        valid_genes = all(
            GENE_MIN <= gene <= GENE_MAX
            for gene in chromosome
        )

        if valid_length and valid_genes:
            valid_count += 1

    count_valid = (
        expected_count is None
        or len(offspring) == expected_count
    )

    print(f"Total offspring : {len(offspring)}")
    print(f"Valid offspring: {valid_count}")
    print(f"Invalid       : {len(offspring) - valid_count}")

    if expected_count is not None:
        print(f"Expected      : {expected_count}")

    if valid_count == len(offspring) and count_valid:
        print("VALIDATION RESULT: ALL OFFSPRING VALID")
        return True

    print("VALIDATION RESULT: INVALID OFFSPRING FOUND")
    return False


def load_parents():
    with open(PARENTS_PATH, "r") as file:
        data = json.load(file)

    return data["parents"]


def save_offspring(offspring):
    output_data = {
        "total_offspring": len(offspring),
        "crossover_rate": CROSSOVER_RATE,
        "chromosome_length": CHROMOSOME_LENGTH,
        "gene_range": [GENE_MIN, GENE_MAX],
        "offspring": offspring
    }

    with open(OUTPUT_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nOffspring berhasil disimpan!")
    print(f"File: {OUTPUT_PATH}")


def display_offspring(offspring):
    print("\n===== CROSSOVER RESULTS =====")

    for individual in offspring:
        crossover_point = individual["crossover_point"]

        if crossover_point is None:
            crossover_info = "No crossover"
        else:
            crossover_info = f"Point {crossover_point}"

        print(
            f"Individual {individual['individual_id']:2d} | "
            f"Parents: {individual['parent1_id']} & "
            f"{individual['parent2_id']} | "
            f"{crossover_info}"
        )


def main():
    print("=" * 50)
    print("ONE-POINT CROSSOVER")
    print("=" * 50)

    selected_parents = load_parents()

    print(f"Selected parents : {len(selected_parents)}")
    print(f"Crossover rate  : {CROSSOVER_RATE}")
    print(f"Chromosome size : {CHROMOSOME_LENGTH}")

    offspring = generate_offspring(
        selected_parents,
        CROSSOVER_RATE
    )

    display_offspring(offspring)

    if validate_offspring(offspring):
        save_offspring(offspring)
        print("\nCROSSOVER COMPLETED")
    else:
        print("\nCROSSOVER FAILED")


if __name__ == "__main__":
    main()
