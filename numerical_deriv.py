"""
Modul Mesin Turunan Numerik (Numerical Differentiation Engine)
Berdasarkan materi kuliah IF4058 Topik Khusus Informatika I: Turunan Numerik oleh Rinaldi Munir.
"""

import math
import numpy as np
import sympy as sp

class NumericalDerivativeEngine:
    @staticmethod
    def get_supported_methods():
        return {
            "d1": {
                "name": "Turunan Pertama (f'(x))",
                "options": [
                    {"id": "forward_oh", "name": "Selisih Maju O(h)", "order": "O(h)", "points": [0, 1], "desc": "(f1 - f0) / h"},
                    {"id": "backward_oh", "name": "Selisih Mundur O(h)", "order": "O(h)", "points": [-1, 0], "desc": "(f0 - f_{-1}) / h"},
                    {"id": "central_oh2", "name": "Selisih Pusat O(h²)", "order": "O(h²)", "points": [-1, 1], "desc": "(f1 - f_{-1}) / (2h)"},
                    {"id": "forward_oh2", "name": "Selisih Maju O(h²) [3 Titik]", "order": "O(h²)", "points": [0, 1, 2], "desc": "(-3f0 + 4f1 - f2) / (2h)"},
                    {"id": "backward_oh2", "name": "Selisih Mundur O(h²) [3 Titik]", "order": "O(h²)", "points": [-2, -1, 0], "desc": "(3f0 - 4f_{-1} + f_{-2}) / (2h)"},
                    {"id": "central_oh4", "name": "Selisih Pusat O(h⁴) [5 Titik]", "order": "O(h⁴)", "points": [-2, -1, 1, 2], "desc": "(-f2 + 8f1 - 8f_{-1} + f_{-2}) / (12h)"}
                ]
            },
            "d2": {
                "name": "Turunan Kedua (f''(x))",
                "options": [
                    {"id": "central_d2_oh2", "name": "Selisih Pusat O(h²)", "order": "O(h²)", "points": [-1, 0, 1], "desc": "(f1 - 2f0 + f_{-1}) / h²"},
                    {"id": "forward_d2_oh", "name": "Selisih Maju O(h)", "order": "O(h)", "points": [0, 1, 2], "desc": "(f2 - 2f1 + f0) / h²"},
                    {"id": "backward_d2_oh", "name": "Selisih Mundur O(h)", "order": "O(h)", "points": [-2, -1, 0], "desc": "(f_{-2} - 2f_{-1} + f0) / h²"},
                    {"id": "forward_d2_oh2", "name": "Selisih Maju O(h²) [4 Titik]", "order": "O(h²)", "points": [0, 1, 2, 3], "desc": "(-f3 + 4f2 - 5f1 + 2f0) / h²"},
                    {"id": "central_d2_oh4", "name": "Selisih Pusat O(h⁴) [5 Titik]", "order": "O(h⁴)", "points": [-2, -1, 0, 1, 2], "desc": "(-f2 + 16f1 - 30f0 + 16f_{-1} - f_{-2}) / (12h²)"}
                ]
            },
            "d3": {
                "name": "Turunan Ketiga (f'''(x))",
                "options": [
                    {"id": "forward_d3_oh", "name": "Selisih Maju O(h)", "order": "O(h)", "points": [0, 1, 2, 3], "desc": "(f3 - 3f2 + 3f1 - f0) / h³"},
                    {"id": "central_d3_oh2", "name": "Selisih Pusat O(h²)", "order": "O(h²)", "points": [-2, -1, 1, 2], "desc": "(f2 - 2f1 + 2f_{-1} - f_{-2}) / (2h³)"}
                ]
            },
            "d4": {
                "name": "Turunan Keempat (f^(4)(x))",
                "options": [
                    {"id": "forward_d4_oh", "name": "Selisih Maju O(h)", "order": "O(h)", "points": [0, 1, 2, 3, 4], "desc": "(f4 - 4f3 + 6f2 - 4f1 + f0) / h⁴"},
                    {"id": "central_d4_oh2", "name": "Selisih Pusat O(h²)", "order": "O(h²)", "points": [-2, -1, 0, 1, 2], "desc": "(f2 - 4f1 + 6f0 - 4f_{-1} + f_{-2}) / h⁴"}
                ]
            }
        }

    @staticmethod
    def calculate_from_points(method_id, point_dict, h):
        """
        point_dict: dictionary dengan kunci offset relatif (-2, -1, 0, 1, 2, ...) dan nilai f(x_i)
        h: langkah step (float)
        """
        f = point_dict
        res = {}

        if method_id == "forward_oh":
            # (f1 - f0) / h
            latex_formula = r"f'(x_0) \approx \frac{f_1 - f_0}{h}"
            numerator = f[1] - f[0]
            val = numerator / h
            steps = f"({f[1]} - {f[0]}) / {h} = {numerator} / {h} = {val:.6f}"
            latex_steps = rf"\frac{{{f[1]} - {f[0]}}}{{{h}}} = {val:.6f}"
            order = "O(h)"
            desc = "Hampiran Selisih Maju Orde O(h)"

        elif method_id == "backward_oh":
            # (f0 - f_{-1}) / h
            latex_formula = r"f'(x_0) \approx \frac{f_0 - f_{-1}}{h}"
            numerator = f[0] - f[-1]
            val = numerator / h
            steps = f"({f[0]} - {f[-1]}) / {h} = {numerator} / {h} = {val:.6f}"
            latex_steps = rf"\frac{{{f[0]} - {f[-1]}}}{{{h}}} = {val:.6f}"
            order = "O(h)"
            desc = "Hampiran Selisih Mundur Orde O(h)"

        elif method_id == "central_oh2":
            # (f1 - f_{-1}) / (2h)
            latex_formula = r"f'(x_0) \approx \frac{f_1 - f_{-1}}{2h}"
            numerator = f[1] - f[-1]
            denom = 2 * h
            val = numerator / denom
            steps = f"({f[1]} - {f[-1]}) / (2 * {h}) = {numerator} / {denom} = {val:.6f}"
            latex_steps = rf"\frac{{{f[1]} - {f[-1]}}}{{2 \times {h}}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Hampiran Selisih Pusat Orde O(h²)"

        elif method_id == "forward_oh2":
            # (-3f0 + 4f1 - f2) / (2h)
            latex_formula = r"f'(x_0) \approx \frac{-3f_0 + 4f_1 - f_2}{2h}"
            numerator = -3 * f[0] + 4 * f[1] - f[2]
            denom = 2 * h
            val = numerator / denom
            steps = f"(-3*{f[0]} + 4*{f[1]} - {f[2]}) / (2 * {h}) = {numerator:.6f} / {denom} = {val:.6f}"
            latex_steps = rf"\frac{{-3({f[0]}) + 4({f[1]}) - ({f[2]})}}{{2({h})}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Hampiran Selisih Maju 3 Titik Orde O(h²)"

        elif method_id == "backward_oh2":
            # (3f0 - 4f_{-1} + f_{-2}) / (2h)
            latex_formula = r"f'(x_0) \approx \frac{3f_0 - 4f_{-1} + f_{-2}}{2h}"
            numerator = 3 * f[0] - 4 * f[-1] + f[-2]
            denom = 2 * h
            val = numerator / denom
            steps = f"(3*{f[0]} - 4*{f[-1]} + {f[-2]}) / (2 * {h}) = {numerator:.6f} / {denom} = {val:.6f}"
            latex_steps = rf"\frac{{3({f[0]}) - 4({f[-1]}) + ({f[-2]})}}{{2({h})}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Hampiran Selisih Mundur 3 Titik Orde O(h²)"

        elif method_id == "central_oh4":
            # (-f2 + 8f1 - 8f_{-1} + f_{-2}) / (12h)
            latex_formula = r"f'(x_0) \approx \frac{-f_2 + 8f_1 - 8f_{-1} + f_{-2}}{12h}"
            numerator = -f[2] + 8 * f[1] - 8 * f[-1] + f[-2]
            denom = 12 * h
            val = numerator / denom
            steps = f"(-{f[2]} + 8*{f[1]} - 8*{f[-1]} + {f[-2]}) / (12 * {h}) = {numerator:.6f} / {denom} = {val:.6f}"
            latex_steps = rf"\frac{{-({f[2]}) + 8({f[1]}) - 8({f[-1]}) + ({f[-2]})}}{{12({h})}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h⁴)"
            desc = "Hampiran Selisih Pusat 5 Titik Orde O(h⁴)"

        elif method_id == "central_d2_oh2":
            # (f1 - 2f0 + f_{-1}) / h^2
            latex_formula = r"f''(x_0) \approx \frac{f_1 - 2f_0 + f_{-1}}{h^2}"
            numerator = f[1] - 2 * f[0] + f[-1]
            denom = h ** 2
            val = numerator / denom
            steps = f"({f[1]} - 2*{f[0]} + {f[-1]}) / ({h}^2) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[1]} - 2({f[0]}) + {f[-1]}}}{{{h}^2}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Turunan Kedua Selisih Pusat Orde O(h²)"

        elif method_id == "forward_d2_oh":
            # (f2 - 2f1 + f0) / h^2
            latex_formula = r"f''(x_0) \approx \frac{f_2 - 2f_1 + f_0}{h^2}"
            numerator = f[2] - 2 * f[1] + f[0]
            denom = h ** 2
            val = numerator / denom
            steps = f"({f[2]} - 2*{f[1]} + {f[0]}) / ({h}^2) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[2]} - 2({f[1]}) + {f[0]}}}{{{h}^2}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h)"
            desc = "Turunan Kedua Selisih Maju Orde O(h)"

        elif method_id == "backward_d2_oh":
            # (f_{-2} - 2f_{-1} + f0) / h^2
            latex_formula = r"f''(x_0) \approx \frac{f_{-2} - 2f_{-1} + f_0}{h^2}"
            numerator = f[-2] - 2 * f[-1] + f[0]
            denom = h ** 2
            val = numerator / denom
            steps = f"({f[-2]} - 2*{f[-1]} + {f[0]}) / ({h}^2) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[-2]} - 2({f[-1]}) + {f[0]}}}{{{h}^2}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h)"
            desc = "Turunan Kedua Selisih Mundur Orde O(h)"

        elif method_id == "forward_d2_oh2":
            # (-f3 + 4f2 - 5f1 + 2f0) / h^2
            latex_formula = r"f''(x_0) \approx \frac{-f_3 + 4f_2 - 5f_1 + 2f_0}{h^2}"
            numerator = -f[3] + 4 * f[2] - 5 * f[1] + 2 * f[0]
            denom = h ** 2
            val = numerator / denom
            steps = f"(-{f[3]} + 4*{f[2]} - 5*{f[1]} + 2*{f[0]}) / ({h}^2) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{-({f[3]}) + 4({f[2]}) - 5({f[1]}) + 2({f[0]})}}{{{h}^2}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Turunan Kedua Selisih Maju 4 Titik Orde O(h²)"

        elif method_id == "central_d2_oh4":
            # (-f2 + 16f1 - 30f0 + 16f_{-1} - f_{-2}) / (12h^2)
            latex_formula = r"f''(x_0) \approx \frac{-f_2 + 16f_1 - 30f_0 + 16f_{-1} - f_{-2}}{12h^2}"
            numerator = -f[2] + 16 * f[1] - 30 * f[0] + 16 * f[-1] - f[-2]
            denom = 12 * (h ** 2)
            val = numerator / denom
            steps = f"(-{f[2]} + 16*{f[1]} - 30*{f[0]} + 16*{f[-1]} - {f[-2]}) / (12 * {h}^2) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{-({f[2]}) + 16({f[1]}) - 30({f[0]}) + 16({f[-1]}) - ({f[-2]})}}{{12({h}^2)}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h⁴)"
            desc = "Turunan Kedua Selisih Pusat 5 Titik Orde O(h⁴)"

        elif method_id == "forward_d3_oh":
            # (f3 - 3f2 + 3f1 - f0) / h^3
            latex_formula = r"f'''(x_0) \approx \frac{f_3 - 3f_2 + 3f_1 - f_0}{h^3}"
            numerator = f[3] - 3 * f[2] + 3 * f[1] - f[0]
            denom = h ** 3
            val = numerator / denom
            steps = f"({f[3]} - 3*{f[2]} + 3*{f[1]} - {f[0]}) / ({h}^3) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[3]} - 3({f[2]}) + 3({f[1]}) - ({f[0]})}}{{{h}^3}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h)"
            desc = "Turunan Ketiga Selisih Maju Orde O(h)"

        elif method_id == "central_d3_oh2":
            # (f2 - 2f1 + 2f_{-1} - f_{-2}) / (2h^3)
            latex_formula = r"f'''(x_0) \approx \frac{f_2 - 2f_1 + 2f_{-1} - f_{-2}}{2h^3}"
            numerator = f[2] - 2 * f[1] + 2 * f[-1] - f[-2]
            denom = 2 * (h ** 3)
            val = numerator / denom
            steps = f"({f[2]} - 2*{f[1]} + 2*{f[-1]} - {f[-2]}) / (2 * {h}^3) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[2]} - 2({f[1]}) + 2({f[-1]}) - ({f[-2]})}}{{2({h}^3)}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Turunan Ketiga Selisih Pusat Orde O(h²)"

        elif method_id == "forward_d4_oh":
            # (f4 - 4f3 + 6f2 - 4f1 + f0) / h^4
            latex_formula = r"f^{(4)}(x_0) \approx \frac{f_4 - 4f_3 + 6f_2 - 4f_1 + f_0}{h^4}"
            numerator = f[4] - 4 * f[3] + 6 * f[2] - 4 * f[1] + f[0]
            denom = h ** 4
            val = numerator / denom
            steps = f"({f[4]} - 4*{f[3]} + 6*{f[2]} - 4*{f[1]} + {f[0]}) / ({h}^4) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[4]} - 4({f[3]}) + 6({f[2]}) - 4({f[1]}) + ({f[0]})}}{{{h}^4}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h)"
            desc = "Turunan Keempat Selisih Maju Orde O(h)"

        elif method_id == "central_d4_oh2":
            # (f2 - 4f1 + 6f0 - 4f_{-1} + f_{-2}) / h^4
            latex_formula = r"f^{(4)}(x_0) \approx \frac{f_2 - 4f_1 + 6f_0 - 4f_{-1} + f_{-2}}{h^4}"
            numerator = f[2] - 4 * f[1] + 6 * f[0] - 4 * f[-1] + f[-2]
            denom = h ** 4
            val = numerator / denom
            steps = f"({f[2]} - 4*{f[1]} + 6*{f[0]} - 4*{f[-1]} + {f[-2]}) / ({h}^4) = {numerator:.6f} / {denom:.6f} = {val:.6f}"
            latex_steps = rf"\frac{{{f[2]} - 4({f[1]}) + 6({f[0]}) - 4({f[-1]}) + ({f[-2]})}}{{{h}^4}} = \frac{{{numerator:.6f}}}{{{denom:.6f}}} = {val:.6f}"
            order = "O(h²)"
            desc = "Turunan Keempat Selisih Pusat Orde O(h²)"

        else:
            raise ValueError(f"Metode tidak dikenali: {method_id}")

        return {
            "method_id": method_id,
            "desc": desc,
            "order": order,
            "value": float(val),
            "latex_formula": latex_formula,
            "latex_steps": latex_steps,
            "text_steps": steps
        }

    @staticmethod
    def parse_table_and_eval(x_arr, y_arr, x_target, method_id, h=None):
        """
        Mengevaluasi turunan dari data tabel diskrit
        """
        x_vals = np.array(x_arr, dtype=float)
        y_vals = np.array(y_arr, dtype=float)

        # Cari index x_target
        matches = np.where(np.isclose(x_vals, x_target, atol=1e-7))[0]
        if len(matches) == 0:
            raise ValueError(f"Titik target x={x_target} tidak ditemukan dalam tabel x!")
        idx = int(matches[0])

        # Step size h
        if h is None:
            if idx < len(x_vals) - 1:
                h = x_vals[idx + 1] - x_vals[idx]
            elif idx > 0:
                h = x_vals[idx] - x_vals[idx - 1]
            else:
                raise ValueError("Tabel minimal memiliki 2 titik data!")

        # Kebutuhan offset
        all_methods = NumericalDerivativeEngine.get_supported_methods()
        method_meta = None
        for cat in all_methods.values():
            for opt in cat["options"]:
                if opt["id"] == method_id:
                    method_meta = opt
                    break

        if not method_meta:
            raise ValueError(f"Metode {method_id} tidak valid.")

        needed_points = method_meta["points"]
        point_dict = {}
        for p in needed_points:
            target_idx = idx + p
            if target_idx < 0 or target_idx >= len(x_vals):
                raise ValueError(
                    f"Metode {method_meta['name']} membutuhkan titik pada offset {p} (indeks {target_idx}), "
                    f"tetapi data tabel hanya memiliki rentang indeks 0 hingga {len(x_vals)-1}. "
                    f"Silakan pilih metode lain (misal: selisih maju jika di batas kiri, atau selisih mundur jika di batas kanan)."
                )
            # Cek apakah interval konstan
            expected_x = x_vals[idx] + p * h
            if not np.isclose(x_vals[target_idx], expected_x, atol=1e-5):
                raise ValueError(
                    f"Jarak data tidak beraturan untuk offset {p}. Nilai x yang ditemukan: {x_vals[target_idx]}, diharapkan: {expected_x}"
                )
            point_dict[p] = y_vals[target_idx]

        calc_result = NumericalDerivativeEngine.calculate_from_points(method_id, point_dict, h)
        calc_result["target_x"] = float(x_target)
        calc_result["target_y"] = float(y_vals[idx])
        calc_result["h"] = float(h)
        calc_result["points_used"] = {int(k): float(v) for k, v in point_dict.items()}
        return calc_result

    @staticmethod
    def evaluate_symbolic_func(expr_str, x_target, h, method_id):
        """
        Mengevaluasi fungsi matematika simbolik (misal: 'exp(x)', 'x*sin(x)', dll)
        Menghitung nilai analitis (eksak) dan nilai hampiran numerik serta error.
        """
        x = sp.Symbol('x')
        # Format string: replace ^ with **
        safe_expr_str = expr_str.replace('^', '**')
        expr = sp.sympify(safe_expr_str)

        all_methods = NumericalDerivativeEngine.get_supported_methods()
        method_meta = None
        deriv_order = 1
        for cat_key, cat in all_methods.items():
            for opt in cat["options"]:
                if opt["id"] == method_id:
                    method_meta = opt
                    deriv_order = int(cat_key.replace("d", ""))
                    break

        if not method_meta:
            raise ValueError(f"Metode {method_id} tidak valid.")

        needed_points = method_meta["points"]
        point_dict = {}
        f_lambdified = sp.lambdify(x, expr, modules=["numpy", "math"])

        for p in needed_points:
            xi = x_target + p * h
            point_dict[p] = float(f_lambdified(xi))

        calc_res = NumericalDerivativeEngine.calculate_from_points(method_id, point_dict, h)

        # Hitung turunan eksak dengan Sympy
        exact_deriv_expr = sp.diff(expr, x, deriv_order)
        exact_lambdified = sp.lambdify(x, exact_deriv_expr, modules=["numpy", "math"])
        exact_val = float(exact_lambdified(x_target))

        num_val = calc_res["value"]
        abs_err = abs(exact_val - num_val)
        rel_err = abs_err / abs(exact_val) * 100 if abs(exact_val) > 1e-12 else 0.0

        calc_res["exact_value"] = exact_val
        calc_res["exact_formula_latex"] = sp.latex(exact_deriv_expr)
        calc_res["func_latex"] = sp.latex(expr)
        calc_res["abs_error"] = abs_err
        calc_res["rel_error_pct"] = rel_err
        calc_res["target_x"] = float(x_target)
        calc_res["target_y"] = float(f_lambdified(x_target))
        calc_res["h"] = float(h)
        calc_res["points_used"] = {int(k): float(v) for k, v in point_dict.items()}

        return calc_res
