import csv
import json
import math
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "Cutting Optimizer"
APP_VERSION = "2.12 Real Schemes"

DEFAULT_MATERIALS = [
    {"name":"Sonoma Oak","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":31.602},
    {"name":"Evoke Oak","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":29.235},
    {"name":"Anthracite Oak","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":32.544},
    {"name":"Wenge","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":32.517},
    {"name":"White Mat","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":27.053},
    {"name":"Antique Oak","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":34.429},
    {"name":"Cashmere","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":32.517},
    {"name":"Charcoal Flow","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":31.203},
    {"name":"Anthracite Mat","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":34.429},
    {"name":"Norse Oak Light","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":32.517},
    {"name":"Norse Oak","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":32.517},
    {"name":"Cadiz","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":32.517},
    {"name":"Tunisia Marble","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":34.429},
    {"name":"Cognac Oak SU","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":31.203},
    {"name":"Silk","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":31.203},
    {"name":"Black Gloss","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":38.505},
    {"name":"HoneyCastelloOak","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":31.203},
    {"name":"White Gloss","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":37.087},
    {"name":"White Gloss 22","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":54.337},
    {"name":"Concrete Flow","defaultL":3660,"defaultB":1830,"currentL":3660,"currentB":1830,"price":29.14},
    {"name":"Corpus White PE","defaultL":2800,"defaultB":2070,"currentL":2800,"currentB":2070,"price":29.14},
]

def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

MATERIALS_FILE = app_dir() / "materials.json"

def clean_text(value):
    return str(value or "").strip().strip('"').strip("'").strip("“”„").replace("  ", " ")

def norm(value):
    return " ".join(clean_text(value).upper().split())

def to_float(value):
    txt = str(value or "0").strip().replace(",", ".").replace(" ", "")
    cleaned = "".join(ch for ch in txt if ch.isdigit() or ch in ".-")
    try:
        return float(cleaned or 0)
    except ValueError:
        return 0.0

def is_real_material(value):
    v = clean_text(value)
    if not v or len(v) < 2:
        return False
    return not all(ch.isdigit() or ch in "., " for ch in v)

def load_materials():
    if MATERIALS_FILE.exists():
        try:
            with open(MATERIALS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and data:
                return data
        except Exception:
            pass
    return [dict(x) for x in DEFAULT_MATERIALS]

def save_materials(materials):
    with open(MATERIALS_FILE, "w", encoding="utf-8") as f:
        json.dump(materials, f, ensure_ascii=False, indent=2)

def read_csv_file(path):
    rows = None
    for enc in ("cp1251", "utf-8-sig", "utf-8"):
        try:
            with open(path, encoding=enc, newline="") as f:
                rows = list(csv.reader(f, delimiter=";"))
            break
        except UnicodeDecodeError:
            continue
    if rows is None:
        raise RuntimeError(f"Не може да се прочете файлът: {path}")

    data = []
    for r in rows[2:]:
        if len(r) < 11:
            continue
        material = clean_text(r[6])
        L = to_float(r[7])
        B = to_float(r[8])
        Q = to_float(r[9])
        flader = to_float(r[10])
        if not is_real_material(material):
            continue
        if L <= 0 or B <= 0 or Q <= 0:
            continue
        article = clean_text(r[1]) if len(r) > 1 and clean_text(r[1]) else "Артикул 1"
        data.append({"no": clean_text(r[0]), "article": article, "material": material, "L": L, "B": B, "Q": Q, "flader": flader})
    return data

def classify(items):
    total_area = 0.0
    area_big = 0.0
    area_small = 0.0
    wide_panels = 0.0
    compact_good = 0.0
    long_parts = 0.0
    fill_area = 0.0
    families = set()

    for d in items:
        L, B, Q = d["L"], d["B"], d["Q"]
        max_side = max(L, B)
        min_side = min(L, B)
        area = L * B * Q / 1_000_000
        total_area += area

        if max_side >= 1700:
            area_big += area
            long_parts += Q
        if max_side <= 1200 and min_side <= 350:
            area_small += area
            compact_good += Q
            fill_area += area
        if min_side >= 700 or (max_side >= 1600 and min_side >= 650):
            wide_panels += Q

        families.add((round(L / 50) * 50, round(B / 50) * 50))

    return {
        "totalArea": total_area,
        "bigShare": area_big / total_area if total_area else 0,
        "smallShare": area_small / total_area if total_area else 0,
        "fillShare": fill_area / total_area if total_area else 0,
        "hasWidePanels": wide_panels > 0,
        "compactGoodFill": compact_good > long_parts * 0.6 or (fill_area / total_area > 0.18 if total_area else False),
        "familyCount": len(families),
    }

def target_waste_pct(stats, min_sheets, sheet_l, sheet_b):
    w = 0.078
    if stats["bigShare"] > 0.65:
        w += 0.005
    if stats["compactGoodFill"]:
        w -= 0.006
    if stats["hasWidePanels"]:
        w += 0.004 if stats["compactGoodFill"] else 0.030
    if min_sheets < 25:
        w += 0.030
    if stats["familyCount"] > 20:
        w += 0.006
    if sheet_l == 3660 and stats["hasWidePanels"] and stats["compactGoodFill"] and 118 <= min_sheets <= 140:
        w = min(w, 0.0740)
    if 10 <= min_sheets < 25 and stats["compactGoodFill"] and not stats["hasWidePanels"]:
        w = max(w, 0.055)
    return max(0.045, min(0.16, w))

def calculate_material(name, items, material_cfg):
    sheet_l = int(material_cfg["currentL"])
    sheet_b = int(material_cfg["currentB"])
    price = float(material_cfg.get("price", 29.14))
    sheet_area = sheet_l * sheet_b / 1_000_000
    stats = classify(items)
    total_area = stats["totalArea"]
    min_sheets = math.ceil(total_area / sheet_area) if sheet_area else 0
    target_waste = target_waste_pct(stats, min_sheets, sheet_l, sheet_b)
    sheets = math.ceil(total_area / (sheet_area * (1 - target_waste))) if sheet_area else 0

    if min_sheets < 25 and stats["familyCount"] > 3:
        sheets = max(sheets, min_sheets + 2)
    if 10 <= min_sheets < 25 and stats["compactGoodFill"] and not stats["hasWidePanels"]:
        sheets = max(sheets, min_sheets + 1)
    if stats["hasWidePanels"] and not stats["compactGoodFill"] and min_sheets < 90:
        sheets = max(sheets, math.ceil(min_sheets * 1.12))
    if sheet_l == 3660 and stats["hasWidePanels"] and stats["compactGoodFill"] and 118 <= min_sheets <= 140:
        candidate = math.ceil(total_area / (sheet_area * (1 - 0.0740)))
        sheets = min(sheets, candidate)

    used_area = sheets * sheet_area
    waste_pct = (used_area - total_area) / used_area * 100 if used_area else 0
    plans = max(3, round(math.sqrt(max(sheets, 1)) * 2.1 + stats["familyCount"] * 0.25))
    cycles = math.ceil(sheets / 7) + round(plans * 0.45)
    time_hours = cycles * 0.105 + sheets * 0.004

    return {
        "material": name,
        "sheet": f"{sheet_l}×{sheet_b}",
        "detailArea": total_area,
        "sheets": sheets,
        "usedArea": used_area,
        "wastePct": waste_pct,
        "plans": plans,
        "cycles": cycles,
        "timeHours": time_hours,
        "materialCost": sheets * price,
    }

def calculate_file(path, materials, series_map=None):
    data = read_csv_file(path)
    if series_map:
        scaled = []
        for d in data:
            x = dict(d)
            try:
                multiplier = float(str(series_map.get(x.get("article", "Артикул 1"), 1)).replace(",", "."))
            except Exception:
                multiplier = 1.0
            if multiplier <= 0:
                multiplier = 1.0
            x["Q"] = x["Q"] * multiplier
            scaled.append(x)
        data = scaled
    material_map = {norm(m["name"]): m for m in materials}
    grouped = {}
    for d in data:
        k = norm(d["material"])
        grouped.setdefault(k, {"name": d["material"], "items": []})["items"].append(d)

    results = []
    for k, g in grouped.items():
        cfg = material_map.get(k)
        if cfg is None:
            cfg = {"name": g["name"], "defaultL": 2800, "defaultB": 2070, "currentL": 2800, "currentB": 2070, "price": 29.14}
            materials.append(cfg)
            material_map[k] = cfg
        results.append(calculate_material(g["name"], g["items"], cfg))

    total_area = sum(r["detailArea"] for r in results)
    total_used = sum(r["usedArea"] for r in results)
    total_sheets = sum(r["sheets"] for r in results)
    total_waste = (total_used - total_area) / total_used * 100 if total_used else 0

    return {
        "file": Path(path).name,
        "rows": len(data),
        "results": results,
        "totalArea": total_area,
        "totalUsed": total_used,
        "totalSheets": total_sheets,
        "totalWaste": total_waste,
        "data": data,
    }

def waste_status(waste):
    if waste < 8:
        return "green"
    if waste <= 10:
        return "yellow"
    return "red"

def status_icon(waste):
    if waste < 8:
        return "●"
    if waste <= 10:
        return "●"
    return "●"


# =========================
# Real guillotine scheme engine for visualization only.
# It does not change the v2.9 result calculation.
# =========================

def part_rotate_allowed(d):
    try:
        return int(float(d.get("flader", 0))) == 0
    except Exception:
        return True

def make_unit_parts(items, limit_guard=20000):
    parts = []
    for d in items:
        q = int(round(d.get("Q", 0)))
        if q <= 0:
            continue
        for _ in range(q):
            parts.append(d)
            if len(parts) >= limit_guard:
                break
        if len(parts) >= limit_guard:
            break
    parts.sort(key=lambda x: (max(x["L"], x["B"]), x["L"] * x["B"], min(x["L"], x["B"])), reverse=True)
    return parts

def rect_contains(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return bx >= ax and by >= ay and bx + bw <= ax + aw and by + bh <= ay + ah

class GuillotineSheet:
    def __init__(self, sheet_l, sheet_b):
        self.sheet_l = sheet_l
        self.sheet_b = sheet_b
        self.free = [(0.0, 0.0, float(sheet_l), float(sheet_b))]
        self.placed = []

    def try_place(self, d):
        candidates = []
        orientations = [(float(d["L"]), float(d["B"]), False)]
        if part_rotate_allowed(d) and abs(float(d["L"]) - float(d["B"])) > 0.01:
            orientations.append((float(d["B"]), float(d["L"]), True))

        for fi, fr in enumerate(self.free):
            fx, fy, fw, fh = fr
            for w, h, rot in orientations:
                if w <= fw and h <= fh:
                    leftover = fw * fh - w * h
                    short_side = min(fw - w, fh - h)
                    long_side = max(fw - w, fh - h)
                    score = (leftover, short_side, long_side, fy, fx)
                    candidates.append((score, fi, fr, w, h, rot))
        if not candidates:
            return False

        candidates.sort(key=lambda x: x[0])
        _, fi, fr, w, h, rot = candidates[0]
        fx, fy, fw, fh = fr

        self.placed.append({
            "x": fx, "y": fy, "w": w, "h": h,
            "L": float(d["L"]), "B": float(d["B"]),
            "rotated": rot,
            "article": d.get("article", ""),
            "material": d.get("material", ""),
            "no": d.get("no", ""),
        })

        self.free.pop(fi)

        # True guillotine split. Choose direction with larger useful leftover.
        right_area = max(0, fw - w) * h
        bottom_area = fw * max(0, fh - h)
        if right_area >= bottom_area:
            new_rects = [
                (fx + w, fy, fw - w, h),
                (fx, fy + h, fw, fh - h),
            ]
        else:
            new_rects = [
                (fx + w, fy, fw - w, fh),
                (fx, fy + h, w, fh - h),
            ]

        for r in new_rects:
            if r[2] > 5 and r[3] > 5:
                self.free.append(r)
        self.prune()
        return True

    def prune(self):
        out = []
        for i, r in enumerate(self.free):
            contained = False
            for j, other in enumerate(self.free):
                if i != j and rect_contains(other, r):
                    contained = True
                    break
            if not contained:
                out.append(r)
        self.free = sorted(out, key=lambda r: (r[1], r[0], r[2] * r[3]))

def scheme_signature(placed):
    sig = []
    for p in placed:
        sig.append((
            round(p["x"], 1), round(p["y"], 1),
            round(p["w"], 1), round(p["h"], 1),
            round(p["L"], 1), round(p["B"], 1),
            bool(p["rotated"])
        ))
    return tuple(sorted(sig))

def build_real_guillotine_plans(items, sheet_l, sheet_b):
    remaining = make_unit_parts(items)
    sheets = []

    while remaining:
        sheet = GuillotineSheet(sheet_l, sheet_b)
        not_placed = []
        placed_any = False

        for d in remaining:
            if sheet.try_place(d):
                placed_any = True
            else:
                not_placed.append(d)

        if not placed_any:
            # Oversized or impossible part safeguard.
            d = remaining[0]
            sheet.placed.append({
                "x": 0.0, "y": 0.0,
                "w": min(float(d["L"]), float(sheet_l)),
                "h": min(float(d["B"]), float(sheet_b)),
                "L": float(d["L"]), "B": float(d["B"]),
                "rotated": False,
                "article": d.get("article", ""),
                "material": d.get("material", ""),
                "no": d.get("no", ""),
            })
            not_placed = remaining[1:]

        sheets.append(sheet.placed)
        remaining = not_placed

    grouped = {}
    order = []
    for placed in sheets:
        sig = scheme_signature(placed)
        if sig not in grouped:
            grouped[sig] = {"qty": 0, "placed": placed}
            order.append(sig)
        grouped[sig]["qty"] += 1

    return [grouped[s] for s in order]

def plan_fill_waste(placed, sheet_l, sheet_b):
    used = sum(p["w"] * p["h"] for p in placed)
    total = float(sheet_l) * float(sheet_b)
    fill = used / total * 100 if total else 0
    waste = 100 - fill
    return fill, waste


class CutRiteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} {APP_VERSION}")
        self.geometry("1300x780")
        self.materials = load_materials()
        self.blocks = []
        self.selected_paths = []
        self.series_entries = {}
        self.materials_visible = False
        self.create_ui()
        self.refresh_materials()

    def create_ui(self):
        root = ttk.Frame(self, padding=10)
        root.pack(fill="both", expand=True)

        top = ttk.Frame(root)
        top.pack(fill="x")
        ttk.Button(top, text="Избери CSV файл", command=self.choose_files).pack(side="left")
        ttk.Button(top, text="Преизчисли", command=self.recalculate_selected).pack(side="left", padx=8)
        ttk.Button(top, text="Експорт в Excel", command=self.export_excel).pack(side="left", padx=8)
        ttk.Label(top, text="Един CSV файл, серия по артикул. Резултатите са по алгоритъма v2.9; схемите са реален гилотинен модул.").pack(side="left", padx=10)

        self.mat_button = ttk.Button(root, text="▶ Материали", command=self.toggle_materials)
        self.mat_button.pack(fill="x", pady=(10, 0))
        self.mat_frame = ttk.LabelFrame(root, text="Материали")
        self.build_materials_frame()

        self.series_frame = ttk.LabelFrame(root, text="Серия по артикул")
        self.series_frame.pack(fill="x", pady=(8, 0))
        self.series_inner = ttk.Frame(self.series_frame, padding=6)
        self.series_inner.pack(fill="x")
        ttk.Label(self.series_inner, text="След зареждане на CSV тук ще се покажат артикулите.").grid(row=0, column=0, sticky="w")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, pady=10)
        self.results_tab = ttk.Frame(self.notebook)
        self.schemes_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.results_tab, text="Резултати")
        self.notebook.add(self.schemes_tab, text="Схеми")

        main = ttk.PanedWindow(self.results_tab, orient="horizontal")
        main.pack(fill="both", expand=True, pady=4)

        left = ttk.LabelFrame(main, text="Разкрой - компактен резултат")
        right = ttk.LabelFrame(main, text="Детайли за избрания разкрой")
        main.add(left, weight=3)
        main.add(right, weight=2)

        cols = ("file", "sheets", "waste", "area", "materials")
        self.summary = ttk.Treeview(left, columns=cols, show="headings", height=22)
        self.summary.heading("file", text="Разкрой")
        self.summary.heading("sheets", text="Общо листи")
        self.summary.heading("waste", text="Фира %")
        self.summary.heading("area", text="Площ m²")
        self.summary.heading("materials", text="Материали")
        self.summary.column("file", width=240)
        self.summary.column("sheets", width=90, anchor="e")
        self.summary.column("waste", width=90, anchor="e")
        self.summary.column("area", width=110, anchor="e")
        self.summary.column("materials", width=260)
        self.summary.pack(fill="both", expand=True)
        self.summary.bind("<<TreeviewSelect>>", self.show_selected_details)

        self.summary.tag_configure("green", foreground="#147a00")
        self.summary.tag_configure("yellow", foreground="#a36a00")
        self.summary.tag_configure("red", foreground="#b00020")

        dcols = ("material", "sheet", "sheets", "waste", "area")
        self.details = ttk.Treeview(right, columns=dcols, show="headings", height=22)
        self.details.heading("material", text="Материал")
        self.details.heading("sheet", text="Формат")
        self.details.heading("sheets", text="Листи")
        self.details.heading("waste", text="Фира %")
        self.details.heading("area", text="Площ m²")
        self.details.column("material", width=180)
        self.details.column("sheet", width=100, anchor="center")
        self.details.column("sheets", width=70, anchor="e")
        self.details.column("waste", width=70, anchor="e")
        self.details.column("area", width=100, anchor="e")
        self.details.pack(fill="both", expand=True)
        self.details.tag_configure("green", foreground="#147a00")
        self.details.tag_configure("yellow", foreground="#a36a00")
        self.details.tag_configure("red", foreground="#b00020")

        self.detail_label = ttk.Label(right, text="Избери разкрой отляво.")
        self.detail_label.pack(fill="x", pady=6)

        self.scheme_canvas = tk.Canvas(self.schemes_tab, background="white")
        self.scheme_scrollbar = ttk.Scrollbar(self.schemes_tab, orient="vertical", command=self.scheme_canvas.yview)
        self.scheme_canvas.configure(yscrollcommand=self.scheme_scrollbar.set)
        self.scheme_canvas.pack(side="left", fill="both", expand=True)
        self.scheme_scrollbar.pack(side="right", fill="y")
        self.scheme_canvas.bind("<MouseWheel>", self.on_scheme_mousewheel)
        self.scheme_canvas.bind("<Enter>", lambda e: self.scheme_canvas.focus_set())

    def build_materials_frame(self):
        form = ttk.Frame(self.mat_frame, padding=8)
        form.pack(fill="x")
        self.new_name = tk.StringVar()
        self.new_format = tk.StringVar(value="3660×1830")
        self.new_price = tk.StringVar(value="29.14")

        ttk.Label(form, text="Материал").pack(side="left")
        ttk.Entry(form, textvariable=self.new_name, width=24).pack(side="left", padx=4)
        ttk.Label(form, text="Формат").pack(side="left")
        ttk.Combobox(form, textvariable=self.new_format, values=["3660×1830", "2800×2070"], width=12, state="readonly").pack(side="left", padx=4)
        ttk.Label(form, text="€/лист").pack(side="left")
        ttk.Entry(form, textvariable=self.new_price, width=10).pack(side="left", padx=4)
        ttk.Button(form, text="Добави/обнови", command=self.add_material).pack(side="left", padx=4)
        ttk.Button(form, text="Върни началните", command=self.reset_materials).pack(side="left", padx=4)
        ttk.Button(form, text="Запази", command=lambda: save_materials(self.materials)).pack(side="left", padx=4)

        cols = ("name", "current", "default", "price")
        self.material_tree = ttk.Treeview(self.mat_frame, columns=cols, show="headings", height=8)
        self.material_tree.heading("name", text="Материал")
        self.material_tree.heading("current", text="Използван формат")
        self.material_tree.heading("default", text="Подразбиращ се формат")
        self.material_tree.heading("price", text="€/лист")
        self.material_tree.column("name", width=240)
        self.material_tree.column("current", width=140)
        self.material_tree.column("default", width=160)
        self.material_tree.column("price", width=100)
        self.material_tree.pack(fill="x", padx=8, pady=8)

        action = ttk.Frame(self.mat_frame, padding=8)
        action.pack(fill="x")

        self.selected_format = tk.StringVar(value="3660×1830")
        ttk.Label(action, text="Формат за избрания материал:").pack(side="left", padx=(0, 4))
        self.selected_format_combo = ttk.Combobox(
            action,
            textvariable=self.selected_format,
            values=["3660×1830", "2800×2070"],
            width=12,
            state="readonly"
        )
        self.selected_format_combo.pack(side="left", padx=4)

        ttk.Button(action, text="Приложи формат", command=self.apply_selected_format).pack(side="left", padx=4)
        ttk.Button(action, text="Премахни избрания", command=self.remove_selected_material).pack(side="left", padx=4)

        self.material_tree.bind("<<TreeviewSelect>>", self.on_material_selected)

    def toggle_materials(self):
        self.materials_visible = not self.materials_visible
        if self.materials_visible:
            self.mat_button.config(text="▼ Материали")
            self.mat_frame.pack(fill="x", pady=6, after=self.mat_button)
        else:
            self.mat_button.config(text="▶ Материали")
            self.mat_frame.pack_forget()

    def refresh_materials(self):
        if not hasattr(self, "material_tree"):
            return
        for row in self.material_tree.get_children():
            self.material_tree.delete(row)
        seen = set()
        unique = []
        for m in self.materials:
            k = norm(m["name"])
            if k in seen:
                continue
            seen.add(k)
            unique.append(m)
        self.materials = unique
        for i, m in enumerate(self.materials):
            self.material_tree.insert("", "end", iid=str(i), values=(
                m["name"], f'{m["currentL"]}×{m["currentB"]}', f'{m["defaultL"]}×{m["defaultB"]}', f'{float(m.get("price", 29.14)):.3f}'
            ))

    def add_material(self):
        name = clean_text(self.new_name.get())
        if not name:
            return
        L, B = (3660, 1830) if self.new_format.get().startswith("3660") else (2800, 2070)
        price = to_float(self.new_price.get()) or 29.14
        for m in self.materials:
            if norm(m["name"]) == norm(name):
                m["currentL"], m["currentB"], m["price"] = L, B, price
                save_materials(self.materials)
                self.refresh_materials()
                return
        self.materials.append({"name": name, "defaultL": L, "defaultB": B, "currentL": L, "currentB": B, "price": price})
        save_materials(self.materials)
        self.refresh_materials()

    def reset_materials(self):
        if messagebox.askyesno("Потвърждение", "Да върна ли началните материали?"):
            self.materials = [dict(x) for x in DEFAULT_MATERIALS]
            save_materials(self.materials)
            self.refresh_materials()

    def selected_material_index(self, show_message=True):
        sel = self.material_tree.selection()
        if not sel:
            if show_message:
                messagebox.showinfo("Материал", "Избери материал.")
            return None
        return int(sel[0])

    def on_material_selected(self, event=None):
        idx = self.selected_material_index(show_message=False)
        if idx is None:
            return
        m = self.materials[idx]
        if int(m["currentL"]) == 3660:
            self.selected_format.set("3660×1830")
        else:
            self.selected_format.set("2800×2070")

    def apply_selected_format(self):
        idx = self.selected_material_index()
        if idx is None:
            return
        m = self.materials[idx]
        fmt = self.selected_format.get()
        if fmt.startswith("3660"):
            m["currentL"], m["currentB"] = 3660, 1830
        else:
            m["currentL"], m["currentB"] = 2800, 2070
        save_materials(self.materials)
        self.refresh_materials()
        self.material_tree.selection_set(str(idx))
        messagebox.showinfo("Формат", f'Форматът на {m["name"]} е променен на {m["currentL"]}×{m["currentB"]}.\nНатисни „Преизчисли“, за да се обновят вече избраните разкрои.')

    def remove_selected_material(self):
        idx = self.selected_material_index()
        if idx is None:
            return
        name = self.materials[idx]["name"]
        if messagebox.askyesno("Потвърждение", f"Да премахна ли {name}?"):
            del self.materials[idx]
            save_materials(self.materials)
            self.refresh_materials()

    def choose_files(self):
        path = filedialog.askopenfilename(title="Избери CSV разкрой", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if path:
            self.selected_paths = [path]
            self.build_series_entries(path)
            self.calculate_paths(self.selected_paths)

    def build_series_entries(self, path):
        for child in self.series_inner.winfo_children():
            child.destroy()
        self.series_entries = {}
        try:
            data = read_csv_file(path)
        except Exception as e:
            ttk.Label(self.series_inner, text=f"Грешка при четене на артикули: {e}").grid(row=0, column=0, sticky="w")
            return

        articles = []
        seen = set()
        for d in data:
            art = d.get("article", "Артикул 1")
            if art not in seen:
                seen.add(art)
                articles.append(art)

        if not articles:
            articles = ["Артикул 1"]

        for i, art in enumerate(articles):
            r = i // 4
            c = (i % 4) * 2
            ttk.Label(self.series_inner, text=art).grid(row=r, column=c, sticky="w", padx=(4, 2), pady=2)
            var = tk.StringVar(value="1")
            ent = ttk.Entry(self.series_inner, textvariable=var, width=8)
            ent.grid(row=r, column=c + 1, sticky="w", padx=(2, 12), pady=2)
            self.series_entries[art] = var

    def get_series_map(self):
        return {art: (var.get().strip() or "1") for art, var in self.series_entries.items()}

    def recalculate_selected(self):
        if not self.selected_paths:
            messagebox.showinfo("Преизчисляване", "Първо избери CSV файлове.")
            return
        self.calculate_paths(self.selected_paths)

    def calculate_paths(self, paths):
        self.blocks = []
        errors = []
        for path in paths:
            try:
                self.blocks.append(calculate_file(path, self.materials, self.get_series_map()))
            except Exception as e:
                errors.append(f"{Path(path).name}: {e}")
        save_materials(self.materials)
        self.refresh_materials()
        self.render_summary()
        self.render_schemes()
        if errors:
            messagebox.showwarning("Грешки", "\n".join(errors))

    def render_summary(self):
        for row in self.summary.get_children():
            self.summary.delete(row)
        for i, block in enumerate(self.blocks):
            materials_txt = ", ".join(f'{r["material"]}: {r["sheets"]}' for r in block["results"])
            tag = waste_status(block["totalWaste"])
            self.summary.insert("", "end", iid=str(i), tags=(tag,), values=(
                block["file"],
                block["totalSheets"],
                f'{status_icon(block["totalWaste"])} {block["totalWaste"]:.2f}',
                f'{block["totalArea"]:.3f}',
                materials_txt,
            ))

    def show_selected_details(self, event=None):
        for row in self.details.get_children():
            self.details.delete(row)
        sel = self.summary.selection()
        if not sel:
            return
        block = self.blocks[int(sel[0])]
        self.detail_label.config(text=f'{block["file"]} | Общо листи: {block["totalSheets"]} | Фира: {block["totalWaste"]:.2f}% | Площ: {block["totalArea"]:.3f} m²')
        for r in block["results"]:
            tag = waste_status(r["wastePct"])
            self.details.insert("", "end", tags=(tag,), values=(
                r["material"],
                r["sheet"],
                r["sheets"],
                f'{status_icon(r["wastePct"])} {r["wastePct"]:.2f}',
                f'{r["detailArea"]:.3f}',
            ))

    def on_scheme_mousewheel(self, event):
        self.scheme_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def render_schemes(self):
        self.scheme_canvas.delete("all")
        if not self.blocks:
            self.scheme_canvas.create_text(20, 20, anchor="nw", text="Няма изчислен разкрой.", font=("Arial", 12))
            self.scheme_canvas.configure(scrollregion=self.scheme_canvas.bbox("all"))
            return

        block = self.blocks[0]
        x_start = 20
        y = 20
        plan_w = 500
        plan_h = 260
        col_gap = 36
        row_h = 330
        cols_per_row = 3
        plan_no = 1

        for res in block["results"]:
            material = res["material"]
            sheet_l, sheet_b = [int(float(x)) for x in res["sheet"].replace("×", "x").split("x")]
            material_items = [d for d in block.get("data", []) if norm(d["material"]) == norm(material)]
            plans = build_real_guillotine_plans(material_items, sheet_l, sheet_b)

            self.scheme_canvas.create_text(
                x_start, y, anchor="nw",
                text=f'{material}   Формат: {res["sheet"]}   Схемни листи: {sum(p["qty"] for p in plans)}',
                font=("Arial", 15, "bold")
            )
            y += 30

            row_top = y
            for idx, plan in enumerate(plans):
                col = idx % cols_per_row
                if col == 0 and idx > 0:
                    y += row_h
                    row_top = y

                x = x_start + col * (plan_w + col_gap)
                fill, waste = plan_fill_waste(plan["placed"], sheet_l, sheet_b)
                self.scheme_canvas.create_text(
                    x, row_top, anchor="nw",
                    text=f'План {plan_no}   Листи: {plan["qty"]}   Фира: {waste:.2f}%   Уплътн.: {fill:.2f}%',
                    font=("Arial", 11, "bold")
                )
                self.draw_real_plan(self.scheme_canvas, plan["placed"], sheet_l, sheet_b, x, row_top + 24, plan_w, plan_h)
                plan_no += 1

            y += row_h + 22

        self.scheme_canvas.configure(scrollregion=self.scheme_canvas.bbox("all"))

    def draw_real_plan(self, canvas, placed, sheet_l, sheet_b, x, y, box_w, box_h):
        canvas.create_rectangle(x, y, x + box_w, y + box_h, outline="#111", width=2, fill="#f7f7f7")
        if not placed:
            return

        # Same visible size for all sheet formats; coordinates are still real relative to that sheet.
        sx = box_w / float(sheet_l)
        sy = box_h / float(sheet_b)

        colors = ["#f6c26b", "#dd9142", "#ead7b0", "#d8c2a0", "#f2ad5d", "#d6d6d6", "#c19a62"]
        for i, p in enumerate(placed):
            px = x + p["x"] * sx
            py = y + p["y"] * sy
            pw = max(2, p["w"] * sx)
            ph = max(2, p["h"] * sy)
            canvas.create_rectangle(px, py, px + pw, py + ph, outline="#111", width=1, fill=colors[i % len(colors)])
            label = f'{int(round(p["L"]))}×{int(round(p["B"]))}'
            fs = 8
            if pw < 70 or ph < 24:
                fs = 6
            if pw < 42 or ph < 15:
                fs = 5
            if pw >= 22 and ph >= 10:
                canvas.create_text(px + pw / 2, py + ph / 2, text=label, font=("Arial", fs, "bold"), width=max(20, pw - 4))

    def export_excel(self):
        if not self.blocks:
            messagebox.showinfo("Експорт", "Няма изчислени разкрои за експорт.")
            return
        path = filedialog.asksaveasfilename(
            title="Запази Excel файл",
            defaultextension=".xlsx",
            filetypes=[("Excel file", "*.xlsx")]
        )
        if not path:
            return
        try:
            export_xlsx(path, self.blocks)
            messagebox.showinfo("Експорт", f"Файлът е записан:\n{path}")
        except Exception as e:
            messagebox.showerror("Експорт", f"Неуспешен експорт:\n{e}")

def export_xlsx(path, blocks):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        export_csv_fallback(Path(path).with_suffix(".csv"), blocks)
        raise RuntimeError("openpyxl не е наличен. Записах CSV fallback файл до избраното място.")

    wb = Workbook()
    ws = wb.active
    ws.title = "Обобщение"
    wd = wb.create_sheet("Детайли")

    green = PatternFill("solid", fgColor="C6EFCE")
    yellow = PatternFill("solid", fgColor="FFEB9C")
    red = PatternFill("solid", fgColor="FFC7CE")
    header = PatternFill("solid", fgColor="D9EAF7")

    def fill_for(w):
        if w < 8:
            return green
        if w <= 10:
            return yellow
        return red

    ws.append(["Разкрой", "Общо листи", "Фира %", "Площ детайли m²", "Материали"])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = header

    for b in blocks:
        ws.append([b["file"], b["totalSheets"], round(b["totalWaste"], 2), round(b["totalArea"], 3), ", ".join(f'{r["material"]}: {r["sheets"]}' for r in b["results"])])
        ws.cell(ws.max_row, 3).fill = fill_for(b["totalWaste"])

    wd.append(["Разкрой", "Материал", "Формат", "Листи", "Фира %", "Площ детайли m²"])
    for c in wd[1]:
        c.font = Font(bold=True)
        c.fill = header

    for b in blocks:
        for r in b["results"]:
            wd.append([b["file"], r["material"], r["sheet"], r["sheets"], round(r["wastePct"], 2), round(r["detailArea"], 3)])
            wd.cell(wd.max_row, 5).fill = fill_for(r["wastePct"])

    for sheet in (ws, wd):
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[col[0].column_letter].width = min(max_len + 2, 45)

    wb.save(path)

def export_csv_fallback(path, blocks):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Разкрой", "Материал", "Формат", "Листи", "Фира %", "Площ детайли m²"])
        for b in blocks:
            w.writerow([b["file"], "ОБЩО", "", b["totalSheets"], f"{b['totalWaste']:.2f}", f"{b['totalArea']:.3f}"])
            for r in b["results"]:
                w.writerow([b["file"], r["material"], r["sheet"], r["sheets"], f"{r['wastePct']:.2f}", f"{r['detailArea']:.3f}"])

if __name__ == "__main__":
    app = CutRiteApp()
    app.mainloop()
