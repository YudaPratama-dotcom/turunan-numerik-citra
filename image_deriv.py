"""
Modul Pengolahan Citra Digital dengan Turunan Numerik 2D & Deteksi Objek
Implementasi deteksi tepi dan lokalisasi objek berdasarkan Slide 31-43 Turunan Numerik (Rinaldi Munir).
Dilengkapi generator sampel matriks numerik 5x5 dan tabel parameter objek terdeteksi.
"""

import os
import io
import base64
import cv2
import numpy as np
from PIL import Image, ImageDraw

DATASET_DIR = os.path.join(os.path.dirname(__file__), "dataset")

class ImageDerivativeEngine:
    @staticmethod
    def get_available_datasets():
        """
        Daftar preset dataset citra dari Kaggle, bahan ajar, dan benchmark.
        """
        datasets = [
            {"id": "kaggle_coins", "name": "Kaggle: Koin & Uang Logam (Coins Dataset)", "type": "kaggle", "filename": "kaggle_coins.png"},
            {"id": "kaggle_blood_cells", "name": "Kaggle: Sel Darah / Mikroskopis (BCCD)", "type": "kaggle", "filename": "kaggle_blood_cells.png"},
            {"id": "kaggle_star", "name": "Kaggle Shapes: Bintang (Four-Shapes)", "type": "kaggle", "filename": "kaggle_star.png"},
            {"id": "kaggle_triangle", "name": "Kaggle Shapes: Segitiga (Four-Shapes)", "type": "kaggle", "filename": "kaggle_triangle.png"},
            {"id": "kaggle_circle", "name": "Kaggle Shapes: Lingkaran (Four-Shapes)", "type": "kaggle", "filename": "kaggle_circle.png"},
            {"id": "kaggle_square", "name": "Kaggle Shapes: Persegi (Four-Shapes)", "type": "kaggle", "filename": "kaggle_square.png"},
            {"id": "rice_grains", "name": "Kaggle: Butiran Beras (Rice Dataset)", "type": "kaggle", "filename": "rice_grains.jpg"},
            {"id": "bottle_tomato", "name": "Slide 34 & 43: Botol & Tomat (Rinaldi Munir)", "type": "lecture", "filename": None},
            {"id": "geometric_slide", "name": "Slide 41: Bentuk Geometris (Curam vs Landai)", "type": "lecture", "filename": None},
            {"id": "coins_benchmark", "name": "Benchmark: Multi-Objek Lingkaran", "type": "benchmark", "filename": "coins_benchmark.jpg"},
        ]
        return datasets

    @staticmethod
    def load_preset_image(preset_id):
        """
        Memuat citra preset berdasarkan ID
        """
        if preset_id == "bottle_tomato":
            return ImageDerivativeEngine.create_sample_bottle_tomato()
        elif preset_id == "geometric_slide":
            return ImageDerivativeEngine.create_sample_geometric()
        
        # Cek di folder dataset
        for ds in ImageDerivativeEngine.get_available_datasets():
            if ds["id"] == preset_id and ds["filename"]:
                fpath = os.path.join(DATASET_DIR, ds["filename"])
                if os.path.exists(fpath):
                    return Image.open(fpath).convert("L")
                
        # Default fallback
        return ImageDerivativeEngine.create_sample_bottle_tomato()

    @staticmethod
    def create_sample_bottle_tomato():
        """
        Membuat gambar sintetis mirip contoh di slide 34 & 43:
        Sebuah botol dan buah tomat di atas meja dengan bayangan dan gradasi intensitas.
        """
        width, height = 260, 260
        img = Image.new("L", (width, height), color=210)
        draw = ImageDraw.Draw(img)

        # Meja (garis horizontal di bawah)
        table_y = 170
        draw.rectangle([0, table_y, width, height], fill=165)
        for y in range(table_y, height, 4):
            draw.line([(0, y), (width, y)], fill=150, width=1)

        # Bayangan botol & tomat di meja
        draw.ellipse([90, 180, 180, 200], fill=110)
        draw.ellipse([130, 190, 200, 210], fill=100)

        # Botol: Badan botol
        draw.rounded_rectangle([95, 75, 135, 185], radius=8, fill=80)
        # Leher botol
        draw.rectangle([105, 45, 125, 80], fill=70)
        # Tutup botol
        draw.rectangle([103, 37, 127, 47], fill=120)
        # Label botol
        draw.rectangle([98, 95, 132, 155], fill=190)
        draw.rectangle([102, 102, 128, 148], fill=60)
        # Pantulan cahaya
        draw.line([(100, 80), (100, 180)], fill=230, width=2)

        # Tomat di depan botol
        draw.ellipse([125, 160, 175, 200], fill=120)
        draw.arc([130, 165, 170, 195], start=40, end=140, fill=80, width=2)
        # Tangkai tomat
        draw.rectangle([147, 153, 153, 163], fill=50)
        draw.polygon([(144, 157), (150, 153), (152, 160)], fill=60)
        # Pantulan cahaya tomat
        draw.ellipse([136, 168, 144, 174], fill=220)

        return img

    @staticmethod
    def create_sample_geometric():
        """
        Bentuk geometris untuk uji kontras tepi curam vs landai (Slide 41).
        """
        width, height = 260, 260
        img = Image.new("L", (width, height), color=240)
        draw = ImageDraw.Draw(img)

        # Persegi curam
        draw.rectangle([30, 30, 110, 110], fill=30)
        # Lingkaran curam
        draw.ellipse([145, 30, 225, 110], fill=70)
        # Segitiga
        draw.polygon([(70, 145), (30, 225), (110, 225)], fill=100)

        # Lingkaran dengan tepi bertingkat (landai)
        for r in range(45, 0, -5):
            val = int(240 - (45 - r) * 4)
            draw.ellipse([185 - r, 185 - r, 185 + r, 185 + r], fill=val)

        return img

    @staticmethod
    def process_edge_and_objects(
        img_input,
        method="central_gradient",
        magnitude_mode="sum_abs",
        threshold=35.0,
        inspect_point=None,
        min_object_area=60
    ):
        """
        Menjalankan turunan numerik 2D, deteksi tepi, lokalisasi objek (bounding box),
        dan ekstraksi sampel matriks angka 5x5.
        """
        if isinstance(img_input, Image.Image):
            gray_img = img_input.convert("L")
        else:
            gray_img = Image.open(img_input).convert("L")

        arr = np.array(gray_img, dtype=np.float64)
        M, N = arr.shape

        fx = np.zeros_like(arr)
        fy = np.zeros_like(arr)
        edge_strength = np.zeros_like(arr)
        method_title = ""
        formula_latex = ""

        if method == "forward_gradient":
            # Slide 36-37:
            # D1(x) = f(x+1, y) - f(x, y)
            # D1(y) = f(x, y+1) - f(x, y)
            method_title = "Turunan Pertama: Selisih Maju (Forward Difference)"
            formula_latex = r"D_1(x) = f(x+1, y) - f(x, y), \quad D_1(y) = f(x, y+1) - f(x, y)"
            fx[:, :-1] = arr[:, 1:] - arr[:, :-1]
            fy[:-1, :] = arr[1:, :] - arr[:-1, :]

        elif method == "central_gradient":
            # Slide 39:
            # D2(x) = (f(x+1, y) - f(x-1, y)) / 2
            # D2(y) = (f(x, y+1) - f(x, y-1)) / 2
            method_title = "Turunan Pertama: Selisih Pusat (Central Difference)"
            formula_latex = r"D_2(x) = \frac{f(x+1, y) - f(x-1, y)}{2}, \quad D_2(y) = \frac{f(x, y+1) - f(x, y-1)}{2}"
            fx[:, 1:-1] = (arr[:, 2:] - arr[:, :-2]) / 2.0
            fy[1:-1, :] = (arr[2:, :] - arr[:-2, :]) / 2.0

        elif method == "laplacian_central":
            # Slide 40:
            # ∇²f = f(x+1,y) + f(x-1,y) + f(x,y+1) + f(x,y-1) - 4f(x,y)
            method_title = "Turunan Kedua: Operator Laplace (Laplacian)"
            formula_latex = r"\nabla^2 f = f(x+1,y) + f(x-1,y) + f(x,y+1) + f(x,y-1) - 4f(x,y)"
            lap = np.zeros_like(arr)
            lap[1:-1, 1:-1] = (
                arr[1:-1, 2:] + arr[1:-1, :-2] +
                arr[2:, 1:-1] + arr[:-2, 1:-1] -
                4.0 * arr[1:-1, 1:-1]
            )
            edge_strength = np.abs(lap)
            # Normalisasi visual turunan kedua parsial
            fx[:, 1:-1] = arr[:, 2:] - 2.0 * arr[:, 1:-1] + arr[:, :-2]
            fy[1:-1, :] = arr[2:, :] - 2.0 * arr[1:-1, :] + arr[:-2, :]

        # Kekuatan Tepi G untuk turunan pertama (Slide 38)
        if method in ["forward_gradient", "central_gradient"]:
            if magnitude_mode == "sum_abs":
                edge_strength = np.abs(fx) + np.abs(fy)
            elif magnitude_mode == "max":
                edge_strength = np.maximum(np.abs(fx), np.abs(fy))
            else:
                edge_strength = np.sqrt(fx**2 + fy**2)

        # Thresholding biner
        binary_edge = np.where(edge_strength >= threshold, 255, 0).astype(np.uint8)

        # ==========================================
        # DETEKSI OBJEK (BOUNDING BOX & CENTROID)
        # ==========================================
        kernel = np.ones((3, 3), np.uint8)
        closed_edge = cv2.morphologyEx(binary_edge, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(closed_edge, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        detected_objects = []
        annotated_bgr = cv2.cvtColor(np.clip(arr, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        obj_counter = 1

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area >= min_object_area:
                x, y, w, h = cv2.boundingRect(cnt)
                M_mom = cv2.moments(cnt)
                cx = int(M_mom["m10"] / M_mom["m00"]) if M_mom["m00"] != 0 else x + w // 2
                cy = int(M_mom["m01"] / M_mom["m00"]) if M_mom["m00"] != 0 else y + h // 2
                mean_grad = float(np.mean(edge_strength[y:y+h, x:x+w]))

                detected_objects.append({
                    "id": f"Objek_{obj_counter}",
                    "x_min": int(x),
                    "y_min": int(y),
                    "width": int(w),
                    "height": int(h),
                    "cx": int(cx),
                    "cy": int(cy),
                    "area": int(area),
                    "mean_gradient": round(mean_grad, 2)
                })

                # Gambarkan Bounding Box hijau neon dan titik centroid merah
                cv2.rectangle(annotated_bgr, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.circle(annotated_bgr, (cx, cy), 3, (0, 0, 255), -1)
                # Label teks
                cv2.rectangle(annotated_bgr, (x, y - 16), (x + 55, y), (0, 255, 0), -1)
                cv2.putText(annotated_bgr, f"#{obj_counter}", (x + 3, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
                obj_counter += 1

        # Urutkan objek dari area terbesar
        detected_objects.sort(key=lambda item: item["area"], reverse=True)

        # ==========================================
        # SAMPEL MATRIKS ANGKA 5x5 (PERMINTAAN DOSEN)
        # ==========================================
        if inspect_point and len(inspect_point) == 2:
            target_x, target_y = int(inspect_point[0]), int(inspect_point[1])
            center_r = int(max(2, min(M - 3, target_y)))
            center_c = int(max(2, min(N - 3, target_x)))
        else:
            # Ambil piksel dengan kekuatan gradien tinggi secara otomatis
            edge_indices = np.argwhere(binary_edge > 0)
            if len(edge_indices) > 0:
                mid_idx = len(edge_indices) // 2
                center_r = int(max(2, min(M - 3, int(edge_indices[mid_idx][0]))))
                center_c = int(max(2, min(N - 3, int(edge_indices[mid_idx][1]))))
            else:
                center_r, center_c = int(M // 2), int(N // 2)

        r0 = int(center_r - 2)
        r1 = int(center_r + 3)
        c0 = int(center_c - 2)
        c1 = int(center_c + 3)

        sub_f = arr[r0:r1, c0:c1].astype(int).tolist()
        sub_fx = np.round(fx[r0:r1, c0:c1], 2).tolist()
        sub_fy = np.round(fy[r0:r1, c0:c1], 2).tolist()
        sub_G = np.round(edge_strength[r0:r1, c0:c1], 2).tolist()
        sub_bin = binary_edge[r0:r1, c0:c1].astype(int).tolist()

        # Trace Hitungan Manual Numerik pada Piksel Tengah (center_c, center_r)
        tc, tr = int(center_c), int(center_r)
        f_val = float(arr[tr, tc])
        f_left = float(arr[tr, tc - 1])
        f_right = float(arr[tr, tc + 1])
        f_up = float(arr[tr - 1, tc])
        f_down = float(arr[tr + 1, tc])

        if method == "forward_gradient":
            trace_fx = f_right - f_val
            trace_fy = f_down - f_val
            trace_fx_text = f"f(x+1, y) - f(x, y) = {f_right:.1f} - {f_val:.1f} = {trace_fx:.2f}"
            trace_fy_text = f"f(x, y+1) - f(x, y) = {f_down:.1f} - {f_val:.1f} = {trace_fy:.2f}"
        elif method == "central_gradient":
            trace_fx = (f_right - f_left) / 2.0
            trace_fy = (f_down - f_up) / 2.0
            trace_fx_text = f"[f(x+1, y) - f(x-1, y)] / 2 = ({f_right:.1f} - {f_left:.1f}) / 2 = {trace_fx:.2f}"
            trace_fy_text = f"[f(x, y+1) - f(x, y-1)] / 2 = ({f_down:.1f} - {f_up:.1f}) / 2 = {trace_fy:.2f}"
        else:
            trace_fx = (f_right - 2 * f_val + f_left)
            trace_fy = (f_down - 2 * f_val + f_up)
            trace_fx_text = f"d²f/dx² = {f_right:.1f} - 2({f_val:.1f}) + {f_left:.1f} = {trace_fx:.2f}"
            trace_fy_text = f"d²f/dy² = {f_down:.1f} - 2({f_val:.1f}) + {f_up:.1f} = {trace_fy:.2f}"

        if method == "laplacian_central":
            trace_G = abs(trace_fx + trace_fy)
            trace_G_text = f"|∇²f| = |{trace_fx:.2f} + {trace_fy:.2f}| = {trace_G:.2f}"
        else:
            trace_G = abs(trace_fx) + abs(trace_fy)
            trace_G_text = f"|fx| + |fy| = |{trace_fx:.2f}| + |{trace_fy:.2f}| = {trace_G:.2f}"

        is_edge_pixel = trace_G >= threshold

        manual_verification = {
            "center_point": {"x": tc, "y": tr},
            "neighbors": {
                "f_center": f_val,
                "f_left": f_left,
                "f_right": f_right,
                "f_up": f_up,
                "f_down": f_down
            },
            "fx_calc": trace_fx_text,
            "fy_calc": trace_fy_text,
            "G_calc": trace_G_text,
            "threshold": threshold,
            "decision": "TEPI OBJEK (255)" if is_edge_pixel else "LATAR BELAKANG (0)"
        }

        # Helper Base64
        def array_to_b64(a, is_bgr=False):
            if is_bgr:
                img = Image.fromarray(a)
            else:
                norm = np.clip(a, 0, 255).astype(np.uint8)
                img = Image.fromarray(norm)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

        return {
            "method": method,
            "method_title": method_title,
            "formula_latex": formula_latex,
            "threshold": threshold,
            "image_dims": {"width": N, "height": M},
            "stats": {
                "total_pixels": int(M * N),
                "edge_pixels": int(np.count_nonzero(binary_edge > 0)),
                "edge_percentage": round(float(np.count_nonzero(binary_edge > 0) / (M * N)) * 100, 2),
                "objects_count": len(detected_objects)
            },
            "detected_objects": detected_objects,
            "sample_matrices": {
                "x_range": list(range(c0, c1)),
                "y_range": list(range(r0, r1)),
                "center_point": {"x": tc, "y": tr},
                "f": sub_f,
                "fx": sub_fx,
                "fy": sub_fy,
                "G": sub_G,
                "binary": sub_bin
            },
            "manual_verification": manual_verification,
            "images": {
                "original": array_to_b64(arr),
                "annotated_objects": array_to_b64(cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB), is_bgr=True),
                "edge_map": array_to_b64(binary_edge),
                "gradient_magnitude": array_to_b64(np.clip(edge_strength, 0, 255))
            }
        }
