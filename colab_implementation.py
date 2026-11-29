"""
Deteksi Objek pada Citra Grayscale Menggunakan Turunan Numerik 2D
Script implementasi lengkap siap pakai untuk Google Colab atau Lokal.
"""

import os
import glob
import urllib.request
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def main():
    print("=" * 70)
    print("IMPLEMENTASI TURUNAN NUMERIK 2D UNTUK DETEKSI OBJEK CITRA GRAYSCALE")
    print("Mata Kuliah: Metode Numerik (Teknik Informatika)")
    print("=" * 70)

    # 1. Unduh / Siapkan Dataset
    dataset_image_path = None
    try:
        import kagglehub
        print("\n[1] Mencoba mengunduh dataset dari Kaggle (smeschke/four-shapes)...")
        path = kagglehub.dataset_download("smeschke/four-shapes")
        all_imgs = glob.glob(os.path.join(path, "**", "*.png"), recursive=True) + glob.glob(os.path.join(path, "**", "*.jpg"), recursive=True)
        if len(all_imgs) > 0:
            dataset_image_path = all_imgs[0]
            print(f" -> Berhasil memuat citra dari Kaggle: {dataset_image_path}")
    except Exception as e:
        print(" -> Info KaggleHub:", e)

    if dataset_image_path is None or not os.path.exists(dataset_image_path):
        print("\n[1] Menggunakan citra benchmark objek koin/lingkaran (fallback URL)...")
        fallback_url = "https://raw.githubusercontent.com/opencv/opencv/master/samples/data/smarties.png"
        dataset_image_path = "sample_objects.png"
        urllib.request.urlretrieve(fallback_url, dataset_image_path)
        print(f" -> Citra siap di: {dataset_image_path}")

    # 2. Prapemrosesan Citra Grayscale
    img_bgr = cv2.imread(dataset_image_path)
    img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    h_orig, w_orig = img_gray.shape
    if w_orig > 300 or h_orig > 300:
        img_gray = cv2.resize(img_gray, (240, 240))

    M, N = img_gray.shape
    print(f"\n[2] Citra berhasil dikonversi ke Grayscale 8-bit ({M} x {N} piksel).")

    # 3. Turunan Numerik Spasial (Slide 36-40 Rinaldi Munir)
    f = img_gray.astype(np.float64)

    # Turunan Pertama Selisih Pusat:
    # fx = (f(x+1, y) - f(x-1, y)) / 2
    # fy = (f(x, y+1) - f(x, y-1)) / 2
    fx_central = np.zeros_like(f)
    fy_central = np.zeros_like(f)
    fx_central[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / 2.0
    fy_central[1:-1, :] = (f[2:, :] - f[:-2, :]) / 2.0

    # Kekuatan Tepi G = |fx| + |fy| (Slide 38)
    G = np.abs(fx_central) + np.abs(fy_central)

    # Thresholding
    T = 35.0
    binary_edge = np.where(G >= T, 255, 0).astype(np.uint8)

    # 4. SAMPEL ANGKA MATRIKS (Permintaan Dosen Metode Numerik)
    edge_indices = np.argwhere(binary_edge > 0)
    if len(edge_indices) > 0:
        sample_r, sample_c = edge_indices[len(edge_indices) // 2]
        r0 = max(1, min(M - 6, sample_r - 2))
        c0 = max(1, min(N - 6, sample_c - 2))
    else:
        r0, c0 = M // 2, N // 2
    r1, c1 = r0 + 5, c0 + 5

    print("\n" + "=" * 70)
    print(f"[3] SAMPEL MATRIKS ANGKA 5x5 PADA AREA TEPI OBJEK (Y: {r0}..{r1-1}, X: {c0}..{c1-1})")
    print("=" * 70)

    sub_f = f[r0:r1, c0:c1].astype(int)
    sub_fx = fx_central[r0:r1, c0:c1]
    sub_fy = fy_central[r0:r1, c0:c1]
    sub_G = G[r0:r1, c0:c1]
    sub_bin = binary_edge[r0:r1, c0:c1]

    row_lbl = [f"Y={r}" for r in range(r0, r1)]
    col_lbl = [f"X={c}" for c in range(c0, c1)]

    print("\n(a) Matriks Intensitas Asli f(x, y) [0..255]:")
    print(pd.DataFrame(sub_f, index=row_lbl, columns=col_lbl))

    print("\n(b) Matriks Turunan Parsial Horisontal fx:")
    print(pd.DataFrame(np.round(sub_fx, 2), index=row_lbl, columns=col_lbl))

    print("\n(c) Matriks Turunan Parsial Vertikal fy:")
    print(pd.DataFrame(np.round(sub_fy, 2), index=row_lbl, columns=col_lbl))

    print("\n(d) Matriks Kekuatan Gradien G = |fx| + |fy|:")
    print(pd.DataFrame(np.round(sub_G, 2), index=row_lbl, columns=col_lbl))

    print(f"\n(e) Matriks Biner Tepi Setelah Thresholding (T = {T}):")
    print(pd.DataFrame(sub_bin, index=row_lbl, columns=col_lbl))

    # Hitungan manual pada 1 piksel
    tr, tc = r0 + 2, c0 + 2
    f_left = f[tr, tc - 1]
    f_right = f[tr, tc + 1]
    f_up = f[tr - 1, tc]
    f_down = f[tr + 1, tc]
    calc_fx = (f_right - f_left) / 2.0
    calc_fy = (f_down - f_up) / 2.0
    calc_G = abs(calc_fx) + abs(calc_fy)
    print("\n" + "-" * 70)
    print(f"VERIFIKASI MANUAL RUMUS NUMERIK PADA PIKSEL (X={tc}, Y={tr}):")
    print(f"  f(x-1, y) = {f_left},  f(x+1, y) = {f_right}")
    print(f"  f(x, y-1) = {f_up},  f(x, y+1) = {f_down}")
    print(f"  fx = ({f_right} - {f_left}) / 2 = {calc_fx:.2f}")
    print(f"  fy = ({f_down} - {f_up}) / 2 = {calc_fy:.2f}")
    print(f"  G  = |{calc_fx:.2f}| + |{calc_fy:.2f}| = {calc_G:.2f}")
    print(f"  Keputusan (G >= {T}): {'TEPI (255)' if calc_G >= T else 'LATAR (0)'}")
    print("-" * 70)

    # 5. Deteksi Objek (Bounding Box & Centroid)
    kernel = np.ones((3, 3), np.uint8)
    closed_edge = cv2.morphologyEx(binary_edge, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(closed_edge, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detected_objects = []
    obj_counter = 1
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= 80:
            x, y, w, h = cv2.boundingRect(cnt)
            M_m = cv2.moments(cnt)
            cx = int(M_m["m10"] / M_m["m00"]) if M_m["m00"] != 0 else x + w // 2
            cy = int(M_m["m01"] / M_m["m00"]) if M_m["m00"] != 0 else y + h // 2
            mean_grad = float(np.mean(G[y:y+h, x:x+w]))
            detected_objects.append({
                "ID": f"Objek_{obj_counter}",
                "X_min": x,
                "Y_min": y,
                "Lebar (W)": w,
                "Tinggi (H)": h,
                "Pusat_X (cx)": cx,
                "Pusat_Y (cy)": cy,
                "Luas (px)": int(area),
                "Rata2_Gradien": round(mean_grad, 2)
            })
            obj_counter += 1

    df_objects = pd.DataFrame(detected_objects)
    print("\n" + "=" * 70)
    print("TABEL HASIL DETEKSI OBJEK (OUTPUT NUMERIK):")
    print("=" * 70)
    if len(df_objects) > 0:
        print(df_objects.to_string(index=False))
    else:
        print("Tidak ada objek terdeteksi dengan threshold saat ini.")

if __name__ == "__main__":
    main()
