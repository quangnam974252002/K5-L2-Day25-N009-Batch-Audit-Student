"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Typical VF Car dimensions (m) from README quick reference
REF_CAR_LWH = (4.42, 1.80, 1.55)
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}
        self._ground = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, np.abs(c * dx + s * dy), np.abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (np.abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        key = (box["frame"], box["box_id"])
        if key not in self._ground:
            pts, u, v = self.footprint(box)
            l, w = box["l"] / 2, box["w"] / 2
            z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
            if len(z) < 12:
                self._ground[key] = None
            else:
                ground = float(np.percentile(z, 5))
                if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
                    self._ground[key] = None
                else:
                    self._ground[key] = ground
        return self._ground[key]

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


def yaw_diff_deg(a, b):
    diff = abs(a - b) % math.tau
    return math.degrees(min(diff, math.tau - diff))


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Detect lot-wide vertical offset (L-Z) using local ground_z and REF_BASE."""
    evidence = {}
    major_hits = []
    minor_signs = []
    for cls, ref in REF_BASE.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        key = cls.lower()
        med_base = round(statistics.median(base(b) for b in group), 3)
        evidence[f"median_base_{key}"] = med_base
        evidence[f"n_{key}"] = len(group)

        dz_vals = []
        for b in group:
            gz = ctx.ground_z(b)
            if gz is not None:
                dz_vals.append(base(b) - gz)
        if len(dz_vals) < 5:
            continue
        med_dz = round(statistics.median(dz_vals), 3)
        e2_rate = round(sum(abs(d) > 0.3 for d in dz_vals) / len(dz_vals), 3)
        evidence[f"median_dz_ground_{key}"] = med_dz
        evidence[f"e2_rate_{key}"] = e2_rate
        evidence[f"n_ground_{key}"] = len(dz_vals)

        if abs(med_dz) > 0.30 and e2_rate >= 0.50:
            if len(dz_vals) >= 12:
                major_hits.append((cls, med_dz, ref))
                evidence[f"ref_{key}"] = ref
                evidence[f"suggested_dz_{key}"] = round(-med_dz, 3)
            minor_signs.append(1 if med_dz > 0 else -1)

    same_sign_multi = len(minor_signs) >= 2 and abs(sum(minor_signs)) == len(minor_signs)
    flag = bool(major_hits or same_sign_multi)
    if flag and major_hits:
        evidence["flagged_classes"] = [c for c, _, _ in major_hits]
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Detect lot-wide dimension scaling (L-SIZE) against Table 4.3 and reference Car sizes."""
    evidence = {}
    flagged = []
    for cls, bounds in SIZES.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        key = cls.lower()
        med_l = round(statistics.median(b["l"] for b in group), 3)
        med_w = round(statistics.median(b["w"] for b in group), 3)
        med_h = round(statistics.median(b["h"] for b in group), 3)
        in_43 = round(
            sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", bounds)) for b in group) / len(group), 3
        )
        e3_bounds = [(lo * 0.85, hi * 1.15) for lo, hi in bounds]
        e3_rate = round(
            sum(any(not (lo <= b[k] <= hi) for k, (lo, hi) in zip("lwh", e3_bounds)) for b in group) / len(group), 3
        )
        evidence[f"n_{key}"] = len(group)
        evidence[f"median_lwh_{key}"] = [med_l, med_w, med_h]
        evidence[f"in_table_43_{key}"] = in_43
        evidence[f"e3_rate_{key}"] = e3_rate

        if len(group) >= 12 and ((in_43 < 0.25 and e3_rate >= 0.25) or e3_rate >= 0.35):
            flagged.append(cls)
            if cls == "Car":
                evidence["suggested_scale_car_vs_vf"] = [
                    round(REF_CAR_LWH[0] / med_l, 3),
                    round(REF_CAR_LWH[1] / med_w, 3),
                    round(REF_CAR_LWH[2] / med_h, 3),
                ]
    flag = bool(flagged)
    if flag:
        evidence["flagged_classes"] = flagged
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """Detect lot-wide horizontal translation (L-XY) via box-vs-LiDAR centroid & 2D alignment gain."""
    evidence = {}
    # 1) Centroid offset inside each box (ctx.points_in) per class
    for cls in ("Car", "Cyclist", "Pedestrian"):
        dxs, dys = [], []
        for b in lot:
            if b["label"] != cls:
                continue
            pts_in = ctx.points_in(b)
            if len(pts_in) >= 15:
                dxs.append(b["x"] - float(np.median(pts_in[:, 0])))
                dys.append(b["y"] - float(np.median(pts_in[:, 1])))
        if len(dxs) >= 5:
            key = cls.lower()
            evidence[f"n_pts_in_{key}"] = len(dxs)
            evidence[f"median_dx_in_{key}"] = round(statistics.median(dxs), 3)
            evidence[f"median_dy_in_{key}"] = round(statistics.median(dys), 3)

    # 2) Vectorized 2D shift scan on non-ground LiDAR points around every box
    dx_chunks, dy_chunks, c_chunks, s_chunks, hl_chunks, hw_chunks = [], [], [], [], [], []
    for b in lot:
        pts = ctx.points(b["frame"])
        gz = ctx.ground_z(b)
        z_floor = (gz + 0.25) if gz is not None else (base(b) + 0.25)
        rad = max(b["l"], b["w"]) / 2 + 1.2
        mask = (
            (np.abs(pts[:, 0] - b["x"]) <= rad)
            & (np.abs(pts[:, 1] - b["y"]) <= rad)
            & (pts[:, 2] >= z_floor)
            & (np.abs(pts[:, 2] - b["z"]) <= b["h"] / 2)
        )
        local = pts[mask, :2]
        if len(local) == 0:
            continue
        dx_chunks.append(local[:, 0] - b["x"])
        dy_chunks.append(local[:, 1] - b["y"])
        n_loc = len(local)
        c_chunks.append(np.full(n_loc, math.cos(b["yaw"]), dtype=np.float32))
        s_chunks.append(np.full(n_loc, math.sin(b["yaw"]), dtype=np.float32))
        hl_chunks.append(np.full(n_loc, b["l"] / 2, dtype=np.float32))
        hw_chunks.append(np.full(n_loc, b["w"] / 2, dtype=np.float32))

    if not dx_chunks or len(lot) < 10:
        return {"flag": False, "type": "L-NONE", "evidence": evidence}

    dx0 = np.concatenate(dx_chunks)
    dy0 = np.concatenate(dy_chunks)
    cs = np.concatenate(c_chunks)
    sn = np.concatenate(s_chunks)
    hl = np.concatenate(hl_chunks)
    hw = np.concatenate(hw_chunks)

    grid = np.linspace(-0.8, 0.8, 9)
    best_cnt = -1
    base_cnt = 0
    best_sx, best_sy = 0.0, 0.0
    for sx in grid:
        dx_s = dx0 - sx
        for sy in grid:
            dy_s = dy0 - sy
            u = np.abs(cs * dx_s + sn * dy_s)
            v = np.abs(-sn * dx_s + cs * dy_s)
            cnt = int(np.count_nonzero((u <= hl) & (v <= hw)))
            if sx == 0.0 and sy == 0.0:
                base_cnt = cnt
            if cnt > best_cnt:
                best_cnt = cnt
                best_sx, best_sy = float(sx), float(sy)

    gain = round(best_cnt / max(base_cnt, 1), 3)
    shift_norm = round(math.hypot(best_sx, best_sy), 3)
    evidence["base_points_in"] = base_cnt
    evidence["best_points_in"] = best_cnt
    evidence["alignment_gain"] = gain
    evidence["suggested_dx"] = round(best_sx, 2)
    evidence["suggested_dy"] = round(best_sy, 2)
    evidence["shift_norm_m"] = shift_norm

    flag = shift_norm >= 0.35 and gain >= 1.25
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Detect Cyclist heading flip (L-YAW) against nearest Car within 8 m (requires camera confirmation)."""
    all_diffs = []
    parallel_diffs = []
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        diff = yaw_diff_deg(b["yaw"], nearest["yaw"])
        all_diffs.append(diff)
        if diff < 45.0 or diff > 135.0:
            parallel_diffs.append(diff)

    if not all_diffs:
        return {"flag": False, "type": "L-NONE", "evidence": {"n_cyclist_car_pairs_8m": 0}}

    opp_all = sum(d > 135.0 for d in all_diffs)
    opp_par = sum(d > 135.0 for d in parallel_diffs)
    opp_all_rate = round(opp_all / len(all_diffs), 3)
    opp_par_rate = round(opp_par / len(parallel_diffs), 3) if parallel_diffs else 0.0
    evidence = {
        "n_cyclist_car_pairs_8m": len(all_diffs),
        "n_opposite_gt135": opp_all,
        "opposite_rate_all": opp_all_rate,
        "n_parallel_pairs": len(parallel_diffs),
        "opposite_rate_parallel": opp_par_rate,
        "median_yaw_diff_deg": round(statistics.median(all_diffs), 1),
        "note": "Can xac nhan bang anh camera it nhat 2 lan",
    }
    flag = len(parallel_diffs) >= 5 and opp_par_rate >= 0.60 and opp_all_rate >= 0.35
    if flag:
        evidence["suggested_dyaw_rad"] = round(math.pi, 4)
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_box_flag_rates(lot, ctx):
    """Track per-lot E2/E3/E6 rates; only flag L-OTHER on extreme systemic ghost-box anomalies."""
    if not lot:
        return {"flag": False, "type": "L-NONE", "evidence": {}}
    counts = {"E2": 0, "E3": 0, "E6": 0}
    for b in lot:
        for code in rule_base(b, ctx) + rule_size(b, ctx) + rule_points(b, ctx):
            counts[code] += 1
    n = len(lot)
    evidence = {
        "n_total": n,
        "e2_rate_all": round(counts["E2"] / n, 3),
        "e3_rate_all": round(counts["E3"] / n, 3),
        "e6_rate_all": round(counts["E6"] / n, 3),
    }
    flag = n >= 20 and evidence["e6_rate_all"] >= 0.60
    return {"flag": flag, "type": "L-OTHER" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes, ctx):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        dzs = [base(b) - gz for b in group if (gz := ctx.ground_z(b)) is not None]
        med_dz = round(statistics.median(dzs), 2) if dzs else "-"
        e2 = sum(bool(rule_base(b, ctx)) for b in group)
        e3 = sum(bool(rule_size(b, ctx)) for b in group)
        e6 = sum(bool(rule_points(b, ctx)) for b in group)
        rows.append((
            name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
            round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2),
            med_dz, round(e2 / len(group), 2), round(e3 / len(group), 2), round(e6 / len(group), 2),
        ))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes, ctx))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base | dz_ground | e2 | e3 | e6")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
