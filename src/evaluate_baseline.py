import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

BASELINE_PATH = os.path.join(OUTPUT_DIR, "baseline_route.json")

def evaluate_baseline():
    with open(BASELINE_PATH, "r") as file:
        data = json.load(file)

    route_nodes = data["route_nodes"]

    total_nodes = data["total_nodes"]
    total_distance = data["total_distance_meters"]

    unique_nodes = len(set(route_nodes))
    repeated_nodes = total_nodes - unique_nodes

    print("===== BASELINE ROUTE EVALUATION =====")
    print(f"Jumlah node route       : {total_nodes}")
    print(f"Jumlah node unik        : {unique_nodes}")
    print(f"Jumlah node berulang   : {repeated_nodes}")
    print(f"Total jarak           : {total_distance:.2f} meter")
    print(f"Total jarak           : {total_distance / 1000:.2f} km")
    print(f"Node awal             : {route_nodes[0]}")
    print(f"Node akhir            : {route_nodes[-1]}")

if __name__ == "__main__":
    evaluate_baseline()