"""
Aplikasi Web Turunan Numerik & Deteksi Objek Citra Grayscale
Backend Flask & REST API Terpadu
"""

import os
import io
import json
import base64
from flask import Flask, request, jsonify, send_from_directory
from PIL import Image

from numerical_deriv import NumericalDerivativeEngine
from image_deriv import ImageDerivativeEngine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

app = Flask(__name__, static_folder=STATIC_DIR)

@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")

@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(STATIC_DIR, path)

@app.route("/api/methods", methods=["GET"])
def get_methods():
    return jsonify({
        "status": "success",
        "data": NumericalDerivativeEngine.get_supported_methods()
    })

@app.route("/api/sample_table", methods=["GET"])
def get_sample_table():
    # Data dari Slide 27 PDF Rinaldi Munir
    return jsonify({
        "status": "success",
        "source": "Slide 27 - Bahan Kuliah IF4058 Rinaldi Munir",
        "x": [1.3, 1.5, 1.7, 1.9, 2.1, 2.3, 2.5],
        "y": [3.669, 4.482, 5.474, 6.686, 8.166, 9.974, 12.182],
        "h": 0.2
    })

@app.route("/api/calculate_table", methods=["POST"])
def calculate_table():
    try:
        data = request.json or {}
        x_arr = data.get("x", [])
        y_arr = data.get("y", [])
        x_target = float(data.get("x_target"))
        method_id = data.get("method_id")
        h = data.get("h", None)
        if h is not None and h != "":
            h = float(h)
        else:
            h = None

        if len(x_arr) != len(y_arr) or len(x_arr) < 2:
            return jsonify({"status": "error", "message": "Data x dan y harus memiliki panjang yang sama dan minimal 2 titik!"}), 400

        result = NumericalDerivativeEngine.parse_table_and_eval(x_arr, y_arr, x_target, method_id, h)
        return jsonify({"status": "success", "data": result})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route("/api/calculate_function", methods=["POST"])
def calculate_function():
    try:
        data = request.json or {}
        expr_str = data.get("function_expr", "").strip()
        x_target = float(data.get("x_target"))
        h = float(data.get("h"))
        method_id = data.get("method_id")

        if not expr_str:
            return jsonify({"status": "error", "message": "Ekspresi fungsi matematika tidak boleh kosong!"}), 400
        if h <= 0:
            return jsonify({"status": "error", "message": "Langkah h harus lebih besar dari 0!"}), 400

        result = NumericalDerivativeEngine.evaluate_symbolic_func(expr_str, x_target, h, method_id)
        return jsonify({"status": "success", "data": result})

    except Exception as e:
        return jsonify({"status": "error", "message": f"Kesalahan evaluasi fungsi: {str(e)}"}), 400

# ==========================================
# ENDPOINT PENGOLAHAN CITRA & DETEKSI OBJEK
# ==========================================

@app.route("/api/dataset_list", methods=["GET"])
def get_dataset_list():
    return jsonify({
        "status": "success",
        "datasets": ImageDerivativeEngine.get_available_datasets()
    })

@app.route("/api/dataset_image/<dataset_id>", methods=["GET"])
def get_dataset_image(dataset_id):
    try:
        pil_img = ImageDerivativeEngine.load_preset_image(dataset_id)
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
        return jsonify({
            "status": "success",
            "dataset_id": dataset_id,
            "image": b64
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/process_image", methods=["POST"])
def process_image():
    try:
        data = request.json or {}
        image_data = data.get("image", None)
        dataset_id = data.get("dataset_id", None)
        method = data.get("method", "central_gradient")
        magnitude_mode = data.get("magnitude_mode", "sum_abs")
        threshold = float(data.get("threshold", 35.0))
        inspect_point = data.get("inspect_point", None) # [x, y]
        min_area = int(data.get("min_area", 60))

        if image_data:
            if "," in image_data:
                image_data = image_data.split(",", 1)[1]
            img_bytes = base64.b64decode(image_data)
            pil_img = Image.open(io.BytesIO(img_bytes))
        elif dataset_id:
            pil_img = ImageDerivativeEngine.load_preset_image(dataset_id)
        else:
            pil_img = ImageDerivativeEngine.load_preset_image("kaggle_coins")

        # Batasi ukuran jika terlalu besar
        max_dim = 360
        if pil_img.width > max_dim or pil_img.height > max_dim:
            pil_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        result = ImageDerivativeEngine.process_edge_and_objects(
            pil_img,
            method=method,
            magnitude_mode=magnitude_mode,
            threshold=threshold,
            inspect_point=inspect_point,
            min_object_area=min_area
        )
        return jsonify({"status": "success", "data": result})

    except Exception as e:
        return jsonify({"status": "error", "message": f"Gagal memproses citra: {str(e)}"}), 400

if __name__ == "__main__":
    print("Memulai server Turunan Numerik pada http://localhost:5000 ...")
    app.run(host="0.0.0.0", port=5000, debug=True)
