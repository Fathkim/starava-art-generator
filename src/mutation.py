
import os
import json
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

OFFSPRING_PATH = os.path.join(OUTPUT_DIR, "offspring.json")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "mutated_population.json")

MUTATION_RATE = 0.01
GENE_MIN = 0
GENE_MAX = 4
CHROMOSOME_LENGTH = 108


def mutate_chromosome(chromosome, mutation_rate=0.01):
    mutated_chromosome = chromosome.copy()
    mutation_count = 0

    for i in range(len(mutated_chromosome)):
        if random.random() < mutation_rate:
            current_gene = mutated_chromosome[i]

            possible_genes = [
                gene
                for gene in range(GENE_MIN, GENE_MAX + 1)
                if gene != current_gene
            ]

            mutated_chromosome[i] = random.choice(possible_genes)
            mutation_count += 1

    return mutated_chromosome, mutation_count


def mutate_population(offspring, mutation_rate=0.01):
    mutated_population = []

    for individual in offspring:
        chromosome, mutation_count = mutate_chromosome(
            individual["chromosome"],
            mutation_rate
        )

        mutated_individual = individual.copy()
        mutated_individual["chromosome"] = chromosome
        mutated_individual["mutation_count"] = mutation_count

        mutated_population.append(mutated_individual)

    return mutated_population


def validate_population(population, expected_count=None):
    print("\n===== MUTATION VALIDATION =====")

    valid_count = 0

    for individual in population:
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
        or len(population) == expected_count
    )

    print(f"Total population : {len(population)}")
    print(f"Valid           : {valid_count}")
    print(f"Invalid         : {len(population) - valid_count}")

    if expected_count is not None:
        print(f"Expected        : {expected_count}")

    if valid_count == len(population) and count_valid:
        print("VALIDATION RESULT: ALL INDIVIDUALS VALID")
        return True

    print("VALIDATION RESULT: INVALID INDIVIDUAL FOUND")
    return False


def load_offspring():
    with open(OFFSPRING_PATH, "r") as file:
        data = json.load(file)

    return data["offspring"]


def save_population(population, mutation_rate=MUTATION_RATE):
    total_mutations = sum(
        individual["mutation_count"]
        for individual in population
    )

    output_data = {
        "population_size": len(population),
        "mutation_rate": mutation_rate,
        "chromosome_length": CHROMOSOME_LENGTH,
        "gene_range": [GENE_MIN, GENE_MAX],
        "total_mutations": total_mutations,
        "population": population
    }

    with open(OUTPUT_PATH, "w") as file:
        json.dump(output_data, file, indent=4)

    print("\nMutated population berhasil disimpan!")
    print(f"Total mutation : {total_mutations}")
    print(f"File          : {OUTPUT_PATH}")


def display_population(population):
    print("\n===== MUTATION RESULTS =====")

    total_mutations = 0

    for individual in population:
        mutation_count = individual["mutation_count"]
        total_mutations += mutation_count

        print(
            f"Individual {individual['individual_id']:2d} | "
            f"Mutations: {mutation_count}"
        )

    print(f"\nTotal mutation: {total_mutations}")


def main():
    print("=" * 50)
    print("MUTATION")
    print("=" * 50)

    offspring = load_offspring()

    print(f"Offspring      : {len(offspring)}")
    print(f"Mutation rate  : {MUTATION_RATE}")
    print(f"Chromosome size: {CHROMOSOME_LENGTH}")

    mutated_population = mutate_population(
        offspring,
        MUTATION_RATE
    )

    display_population(mutated_population)

    if validate_population(mutated_population):
        save_population(mutated_population, MUTATION_RATE)
        print("\nMUTATION COMPLETED")
    else:
        print("\nMUTATION FAILED")


if __name__ == "__main__":
    main()
