
import sys
import json
import uuid
import threading
import traceback
import re

from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

import cv2
import numpy as np
import osmnx as ox
import folium

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    url_for,
    send_file
)

from werkzeug.utils import secure_filename


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

GRAPH_PATH = BASE_DIR / "outputs" / "road_network.graphml"

UPLOAD_DIR = BASE_DIR / "static" / "uploads"
RESULT_DIR = BASE_DIR / "outputs" / "web_results"
MAP_DIR = BASE_DIR / "static" / "results"

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

MAX_FILE_SIZE = 8 * 1024 * 1024

WEB_GENERATIONS = 30

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)
MAP_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# IMPORT EXISTING PROJECT MODULES
# ==================================================

from batch_image_processing import process_image

from map_points_to_roads import map_points_to_coordinates

from candidate_nodes import generate_candidate_nodes

from route_generator import (
    generate_route,
    calculate_route_length
)

import batch_ga_runner as ga_runner


# ==================================================
# FLASK APPLICATION
# ==================================================

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

ROAD_GRAPH = None

JOBS = {}
JOBS_LOCK = threading.Lock()

# Mencegah beberapa GA berjalan bersamaan.
PROCESSING_LOCK = threading.Lock()


# ==================================================
# JOB MANAGEMENT
# ==================================================

def update_job(job_id, **updates):

    with JOBS_LOCK:

        if job_id in JOBS:
            JOBS[job_id].update(updates)


def get_job(job_id):

    with JOBS_LOCK:

        job = JOBS.get(job_id)

        if job is None:
            return None

        return dict(job)


# ==================================================
# LOAD ROAD NETWORK
# ==================================================

def get_road_network():

    global ROAD_GRAPH

    if ROAD_GRAPH is None:

        print("\nMemuat road network Bandung...")

        if not GRAPH_PATH.exists():
            raise FileNotFoundError(
                "Road network tidak ditemukan."
            )

        ROAD_GRAPH = ox.load_graphml(GRAPH_PATH)

        print(
            f"Road network siap: "
            f"{len(ROAD_GRAPH.nodes)} nodes"
        )

    return ROAD_GRAPH


# ==================================================
# CREATE INTERACTIVE MAP
# ==================================================

def create_route_map(graph, route_data, job_id):

    route_nodes = route_data["route_nodes"]

    if len(route_nodes) < 2:
        raise ValueError(
            "Rute tidak memiliki cukup node."
        )

    coordinates = []

    for node_id in route_nodes:

        node = graph.nodes[int(node_id)]

        coordinates.append([
            node["y"],
            node["x"]
        ])

    center = coordinates[len(coordinates) // 2]

    route_map = folium.Map(
        location=center,
        zoom_start=15,
        tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
        attr="© OpenStreetMap contributors | HOT",
        control_scale=True
    )

    folium.PolyLine(
        coordinates,
        color="red",
        weight=5,
        opacity=0.85,
        tooltip="Genetic Algorithm Route"
    ).add_to(route_map)

    folium.Marker(
        coordinates[0],
        tooltip="Start",
        icon=folium.Icon(
            color="green",
            icon="play",
            prefix="fa"
        )
    ).add_to(route_map)

    folium.Marker(
        coordinates[-1],
        tooltip="Finish",
        icon=folium.Icon(
            color="red",
            icon="stop",
            prefix="fa"
        )
    ).add_to(route_map)

    route_map.fit_bounds(coordinates)

    map_path = MAP_DIR / job_id
    map_path.mkdir(parents=True, exist_ok=True)

    route_map.save(
        str(map_path / "route_map.html")
    )

    return f"results/{job_id}/route_map.html"


# ==================================================
# BACKGROUND JOB
# ==================================================

def process_job(job_id, upload_path, original_name):

    try:

        # Satu proses GA berjalan pada satu waktu.
        update_job(
            job_id,
            status="queued",
            stage="queued",
            message="Menunggu proses sebelumnya selesai..."
        )

        with PROCESSING_LOCK:

            print("\n" + "=" * 55)
            print("STARAVA ART GENERATOR - WEB PROCESSING")
            print("=" * 55)

            # ------------------------------------------
            # 1. IMAGE PROCESSING
            # ------------------------------------------

            update_job(
                job_id,
                status="processing",
                progress=3,
                stage="image_processing",
                message="Memproses gambar silhouette..."
            )

            processed, status = process_image(upload_path)

            if processed is None:
                raise ValueError(status)

            target_points = processed["normalized_points"]

            if (
                target_points.ndim != 2
                or target_points.shape[1] != 2
                or len(target_points) < 3
                or not np.isfinite(target_points).all()
            ):
                raise ValueError(
                    "Contour gambar tidak valid."
                )

            print(
                f"Contour points: {len(target_points)}"
            )

            job_output_dir = RESULT_DIR / job_id
            job_output_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            np.save(
                job_output_dir / "target_points.npy",
                target_points
            )

            update_job(
                job_id,
                progress=8,
                stage="image_processing",
                message="Image processing berhasil."
            )

            # ------------------------------------------
            # 2. LOAD ROAD NETWORK
            # ------------------------------------------

            update_job(
                job_id,
                progress=10,
                stage="road_network",
                message="Memuat jaringan jalan Bandung..."
            )

            graph = get_road_network()

            # ------------------------------------------
            # 3. MAP POINTS AND CANDIDATES
            # ------------------------------------------

            update_job(
                job_id,
                progress=15,
                stage="mapping",
                message="Memetakan titik silhouette ke jalan..."
            )

            mapped_points = map_points_to_coordinates(
                graph,
                target_points
            )

            candidate_data = generate_candidate_nodes(
                graph,
                target_points
            )

            if len(mapped_points) != len(target_points):
                raise RuntimeError(
                    "Jumlah mapped points tidak sesuai."
                )

            if len(candidate_data) != len(target_points):
                raise RuntimeError(
                    "Jumlah candidate nodes tidak sesuai."
                )

            if any(
                not item.get("candidates")
                for item in candidate_data
            ):
                raise RuntimeError(
                    "Ada titik tanpa kandidat jalan."
                )

            # ------------------------------------------
            # 4. BASELINE ROUTE
            # ------------------------------------------

            update_job(
                job_id,
                progress=25,
                stage="baseline",
                message="Membuat baseline route..."
            )

            baseline_route = generate_route(
                graph,
                mapped_points
            )

            if (
                not baseline_route
                or len(baseline_route) < 2
            ):
                raise RuntimeError(
                    "Baseline route tidak valid."
                )

            baseline_distance = calculate_route_length(
                graph,
                baseline_route
            )

            if baseline_distance <= 0:
                raise RuntimeError(
                    "Baseline distance tidak valid."
                )

            print(
                f"Baseline distance: "
                f"{baseline_distance / 1000:.2f} km"
            )

            update_job(
                job_id,
                progress=30,
                stage="genetic_algorithm",
                message="Menjalankan Genetic Algorithm..."
            )

            # ------------------------------------------
            # 5. GENETIC ALGORITHM PROGRESS CALLBACK
            # ------------------------------------------

            def progress_callback(
                current_generation,
                total_generations,
                metrics
            ):

                progress = 30 + int(
                    (current_generation / total_generations) * 65
                )

                update_job(
                    job_id,
                    progress=progress,
                    stage="genetic_algorithm",
                    message=(
                        f"Optimizing route: "
                        f"Generation {current_generation}/"
                        f"{total_generations}"
                    ),
                    current_generation=current_generation,
                    total_generations=total_generations,
                    metrics=metrics
                )

            # ------------------------------------------
            # 6. RUN GENETIC ALGORITHM
            # ------------------------------------------

            ga_result = ga_runner.run_ga_for_image(
                graph=graph,
                target_points=target_points,
                candidate_data=candidate_data,
                baseline_distance=baseline_distance,
                image_name=job_id,
                image_index=0,
                output_root=RESULT_DIR,
                generations=WEB_GENERATIONS,
                progress_callback=progress_callback
            )

            if ga_result["status"] != "success":
                raise RuntimeError(
                    "Genetic Algorithm gagal."
                )

            # ------------------------------------------
            # 7. LOAD BEST ROUTE
            # ------------------------------------------

            update_job(
                job_id,
                progress=96,
                stage="creating_map",
                message="Menyiapkan hasil rute..."
            )

            route_path = (
                job_output_dir / "ga_best_route.json"
            )

            with route_path.open(
                "r",
                encoding="utf-8"
            ) as file:

                route_data = json.load(file)

            # ------------------------------------------
            # 8. CREATE MAP
            # ------------------------------------------

            map_file = create_route_map(
                graph,
                route_data,
                job_id
            )

            result = {
                "job_id": job_id,
                "image_name": original_name,

                "image_url": f"/static/uploads/{upload_path.name}",

                "map_url": f"/static/{map_file}",

                "fitness": ga_result["best_fitness"],

                "shape_error": ga_result["best_shape_error"],

                "distance_km": ga_result["best_route_distance_km"],

                "baseline_km": baseline_distance / 1000,

                "total_nodes": route_data["total_nodes"],

                "generation_found": ga_result["generation_found"] + 1
            }

            # ------------------------------------------
            # 9. JOB COMPLETED
            # ------------------------------------------

            update_job(
                job_id,
                status="completed",
                stage="completed",
                progress=100,
                message="Route generated successfully!",
                result=result
            )

            print("\nPemrosesan berhasil!")
            print(f"Job ID: {job_id}")

    except Exception as error:

        traceback.print_exc()

        error_path = RESULT_DIR / job_id / "error.txt"

        error_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        error_path.write_text(
            traceback.format_exc(),
            encoding="utf-8"
        )

        update_job(
            job_id,
            status="failed",
            stage="failed",
            message="Pemrosesan gagal.",
            error=str(error)
        )


# ==================================================
# HOME PAGE
# ==================================================

@app.route("/")
def index():

    return render_template("index.html")


# ==================================================
# GENERATE ROUTE - START BACKGROUND JOB
# ==================================================

@app.route("/generate", methods=["POST"])
def generate():

    uploaded_file = request.files.get("image")

    if (
        uploaded_file is None
        or not uploaded_file.filename
    ):

        return render_template(
            "index.html",
            error="Silakan pilih gambar terlebih dahulu."
        )

    original_name = secure_filename(
        uploaded_file.filename
    )

    extension = (
        Path(original_name).suffix.lower().lstrip(".")
    )

    if extension not in ALLOWED_EXTENSIONS:

        return render_template(
            "index.html",
            error="Format gambar harus PNG, JPG, atau JPEG."
        )

    job_id = uuid.uuid4().hex[:12]

    upload_path = (
        UPLOAD_DIR / f"{job_id}.{extension}"
    )

    try:

        uploaded_file.save(upload_path)

        JOBS[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "stage": "queued",
            "progress": 0,
            "message": "Upload berhasil. Menyiapkan proses...",
            "current_generation": 0,
            "total_generations": WEB_GENERATIONS,
            "metrics": {},
            "result": None,
            "error": None
        }

        worker = threading.Thread(
            target=process_job,
            args=(
                job_id,
                upload_path,
                original_name
            ),
            daemon=True
        )

        worker.start()

        return render_template(
            "index.html",
            job_id=job_id,
            processing=True,
            image_name=original_name
        )

    except Exception as error:

        traceback.print_exc()

        return render_template(
            "index.html",
            error=f"Gagal memulai proses: {str(error)}"
        )


# ==================================================
# PROGRESS API
# ==================================================

@app.route("/progress/<job_id>")
def get_progress(job_id):

    job = get_job(job_id)

    if job is None:

        return jsonify({
            "status": "not_found",
            "message": "Job tidak ditemukan."
        }), 404

    return jsonify(job)


# ==================================================
# RESULT PAGE
# ==================================================

@app.route("/result/<job_id>")
def show_result(job_id):

    job = get_job(job_id)

    if job is None:
        return "Job tidak ditemukan.", 404

    if job["status"] == "failed":

        return render_template(
            "index.html",
            error=job.get("error")
        )

    if job["status"] != "completed":
        return "Proses belum selesai.", 202

    return render_template(
        "index.html",
        result=job["result"]
    )


# ==================================================
# DOWNLOAD GPX - FULL ROAD GEOMETRY
# ==================================================

@app.route("/download/<job_id>")
def download_gpx(job_id):

    if not re.fullmatch(r"[a-f0-9]{12}", job_id):
        return "Invalid job ID.", 400

    route_path = RESULT_DIR / job_id / "ga_best_route.json"

    if not route_path.is_file():
        return "Route tidak ditemukan.", 404

    try:

        from shapely.ops import linemerge

        with route_path.open("r", encoding="utf-8") as file:
            route_data = json.load(file)

        if route_data.get("status") != "success":
            return "Route belum berhasil dibuat.", 400

        route_nodes = route_data.get("route_nodes", [])

        if len(route_nodes) < 2:
            return "Route tidak valid.", 400

        graph = get_road_network()

        def distance_squared(a, b):
            return (
                (a[0] - b[0]) ** 2
                + (a[1] - b[1]) ** 2
            )

        track_coordinates = []

        for u, v in zip(route_nodes[:-1], route_nodes[1:]):

            u = int(u)
            v = int(v)

            edges = graph.get_edge_data(u, v)

            if not edges:
                raise ValueError(
                    f"Edge {u} -> {v} tidak ditemukan."
                )

            edge = min(
                edges.values(),
                key=lambda item: float(
                    item.get("length", float("inf"))
                )
            )

            node_u = graph.nodes[u]
            node_v = graph.nodes[v]

            start_coordinate = (
                float(node_u["x"]),
                float(node_u["y"])
            )

            end_coordinate = (
                float(node_v["x"]),
                float(node_v["y"])
            )

            geometry = edge.get("geometry")

            if geometry is None:

                edge_coordinates = [
                    start_coordinate,
                    end_coordinate
                ]

            else:

                if geometry.geom_type == "LineString":
                    line = geometry

                elif geometry.geom_type == "MultiLineString":
                    line = linemerge(geometry)

                    if line.geom_type != "LineString":
                        raise ValueError(
                            f"Geometry edge {u} -> {v} "
                            "tidak dapat digabung menjadi LineString."
                        )

                else:
                    raise ValueError(
                        f"Geometry edge {u} -> {v} "
                        f"tidak didukung: {geometry.geom_type}"
                    )

                edge_coordinates = [
                    (float(lon), float(lat))
                    for lon, lat in line.coords
                ]

                if len(edge_coordinates) < 2:
                    raise ValueError(
                        f"Geometry edge {u} -> {v} tidak valid."
                    )

                if (
                    distance_squared(
                        edge_coordinates[-1],
                        start_coordinate
                    )
                    <
                    distance_squared(
                        edge_coordinates[0],
                        start_coordinate
                    )
                ):
                    edge_coordinates.reverse()

                if (
                    distance_squared(
                        edge_coordinates[0],
                        start_coordinate
                    ) > 1e-12
                ):
                    edge_coordinates.insert(
                        0,
                        start_coordinate
                    )

                if (
                    distance_squared(
                        edge_coordinates[-1],
                        end_coordinate
                    ) > 1e-12
                ):
                    edge_coordinates.append(
                        end_coordinate
                    )

            for coordinate in edge_coordinates:

                if (
                    not track_coordinates
                    or distance_squared(
                        track_coordinates[-1],
                        coordinate
                    ) > 1e-18
                ):
                    track_coordinates.append(coordinate)

        if len(track_coordinates) < 2:
            raise ValueError(
                "Koordinat GPX tidak mencukupi."
            )

        # Create GPX XML
        namespace = "http://www.topografix.com/GPX/1/1"

        ET.register_namespace("", namespace)

        def tag(name):
            return f"{{{namespace}}}{name}"

        root = ET.Element(
            tag("gpx"),
            {
                "version": "1.1",
                "creator": "Starava Art Generator"
            }
        )

        track = ET.SubElement(root, tag("trk"))

        ET.SubElement(
            track,
            tag("name")
        ).text = f"Starava Route {job_id}"

        segment = ET.SubElement(
            track,
            tag("trkseg")
        )

        # Write every intermediate road coordinate
        for lon, lat in track_coordinates:

            ET.SubElement(
                segment,
                tag("trkpt"),
                {
                    "lat": f"{lat:.8f}",
                    "lon": f"{lon:.8f}"
                }
            )

        # Generate GPX file
        gpx_content = ET.tostring(
            root,
            encoding="utf-8",
            xml_declaration=True
        )

        gpx_file = BytesIO(gpx_content)
        gpx_file.seek(0)

        print(
            f"GPX generated: {len(track_coordinates)} track points"
        )

        print(
            f"GA distance: "
            f"{route_data['total_distance_meters'] / 1000:.3f} km"
        )

        return send_file(
            gpx_file,
            mimetype="application/gpx+xml",
            as_attachment=True,
            download_name=f"starava_{job_id}.gpx"
        )

    except Exception as error:

        traceback.print_exc()

        return f"Gagal membuat GPX: {str(error)}", 500

# ==================================================
# ERROR HANDLER
# ==================================================

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "index.html",
        error="Ukuran gambar maksimal 8 MB."
    ), 413


# ==================================================
# RUN APPLICATION
# ==================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        threaded=True,
        use_reloader=False
    )
