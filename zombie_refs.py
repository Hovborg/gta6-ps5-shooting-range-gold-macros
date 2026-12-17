"""Build local Zombie Advanced or Master reference packs from the player's labelled 720p frames."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np

import spil
from motor.loop_player import package
from saloon_refs import read


def rows(src, filename, fields):
    with (src / filename).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != fields.split():
            raise ValueError(f"Check the header in {filename}")
        for item in reader:
            name = item["file"]
            if not name or Path(name).name != name or Path(name).suffix.lower() != ".png":
                raise ValueError(f"Use local PNG filenames in {filename}")
            frame = read(src, name, (720, 1280))
            x, y = float(item["x"]), float(item["y"])
            if not (0 <= x < 1280 and 0 <= y < 720):
                raise ValueError(f"Check pixel coordinates for {name}")
            yield frame, (x, y), item


def pose(model, target, pixel):
    """Solve for the two camera angles given one visible landmark."""
    v = np.zeros(2)
    for _ in range(8):
        point = np.array(model.skaerm(target, v))
        delta = np.stack([model.skaerm(target, v + d) for d in np.eye(2) * .0001]) - point
        v += np.linalg.solve(delta.T, pixel - point) * .0001
    if not np.linalg.norm(np.subtract(model.skaerm(target, v), pixel)) < 1:
        raise ValueError("Check landmark coordinates")
    return v


def backdrop(src, view, model):
    totals = np.zeros((3, view.H, view.B), np.float32)
    for f, pixel, item in rows(src, "views.csv", "file x y ref_x ref_y"):
        target = float(item["ref_x"]), float(item["ref_y"])
        if not (0 <= target[0] <= 2100 and 0 <= target[1] <= 720):
            raise ValueError("Check landmark coordinates")
        v = pose(model, target, pixel)
        p, q, weight = view.fold_ud(f, v, model)
        totals += np.stack((p * weight, q * weight, weight))
    p, q, w = totals
    if np.count_nonzero(w) < .1 * w.size:
        raise ValueError("Add clear aimed views to views.csv")
    return dict(p=p / np.maximum(w, 1), q=q / np.maximum(w, 1), w=w)


def targets(src, game, model, view):
    result = {}
    for f, pixel, item in rows(src, "targets.csv", "file x y type scale"):
        kind = item["type"]
        scale = float(item["scale"])
        if scale not in game.zfigur.NAER.get(kind, ()) or kind + "_image" in result:
            raise ValueError(f"Supply each of {', '.join(game.zfigur.NAER)} once at an allowed scale")
        v, _ = view.vinkel(f, model)
        if v is None:
            raise ValueError(f"Cannot align {kind}. Add a similar aimed view to views.csv")
        x, y = model.hjem(pixel, v)
        low, high = game.zfigur.YH.get(kind, game.zfigur.YH_)
        if not (390 <= x <= game.zfigur.X0 + game.zfigur.B - 10 and low <= y <= high):
            raise ValueError(f"Check the landmark and head position for {kind}")
        # Restore the target to scale 1 at triple resolution, centred on its head.
        # A civilian can approach the left edge of the usable view.
        cx, cy = (54 if kind == "E" else 84), 48
        width, height = 2 * cx, {"G": 153, "H": 132, "I": 93}.get(kind, 228)
        step = scale / 3.
        offset = np.array([[step, 0, x - cx * step], [0, step, y - cy * step], [0, 0, 1.]])
        chip = cv.warpPerspective(f, model.H(v) @ offset, (width, height),
                                  flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP)
        mask = np.zeros((height, width), np.uint8)
        rx, ry = game.zfigur.FACE[kind]
        cv.ellipse(mask, (cx, cy), (int(3 * rx + 10), int(3 * ry + 10)), 0, 0, 360, 255, -1)
        cv.ellipse(mask, (cx, (height + cy) // 2), (cx - 6, (height - cy) // 2 - 3),
                   0, 0, 360, 255, -1)
        if kind == "H":
            # The car below this crawler stays in the scene after the target falls.
            mask[:12] = mask[82:] = 0
            mask[:, :10] = mask[:, -10:] = 0
        result[kind + "_image"] = chip
        result[kind + "_mask"] = mask
        result[kind + "_center"] = np.array([cx, cy])
    return result


def build(src, dest, game):
    view = import_module(game.__package__ + ".zkant")
    model = game.HModel() if hasattr(game, "HModel") else import_module(game.__package__ + ".zbane").ZModel()
    packs = {"backdrop": backdrop(src, view, model)}
    alignment = view.Vinkel(packs["backdrop"])
    if hasattr(game, "ShotgunView"):
        alignment = game.ShotgunView(alignment)
    packs["targets"] = targets(src, game, model, alignment)
    packs["score"] = {f"t{i}": cv.resize(read(src, f"score-{i}.png").min(2), (14, 22),
                                        interpolation=cv.INTER_AREA) for i in range(10)}
    packs["clock"] = {"t": np.stack([read(src, f"clock-{i}.png", (18, 10)).min(2)
                                     for i in range(10)])}
    packs["multiplier"] = {f"x{i}": read(src, f"x{i}.png", (22, 26)).min(2) for i in range(1, 6)}
    for name in packs:
        if (dest / f"{name}.npz").exists():
            raise FileExistsError(f"{name}.npz exists. Choose a new --data directory.")
    with TemporaryDirectory() as temp:
        for name, pack in packs.items():
            np.savez_compressed(Path(temp) / f"{name}.npz", **pack)
        refs = game.References(dest, Path(temp))
        with ThreadPoolExecutor(max_workers=12) as pool:
            for frame, pixel, item in rows(src, "targets.csv", "file x y type scale"):
                v, _ = refs.view.vinkel(frame, refs.model)
                if v is None:
                    raise ValueError(f"Check alignment for {item['file']}")
                x, y = refs.model.hjem(pixel, v)
                field = game.zfigur.udfold(frame, v, refs.model)
                found = game.zfigur.find(*field, refs.templates, pool)
                if hasattr(game, "godt"):
                    found = [d for d in found if game.godt(d)]
                if not any(d.n == item["type"] and abs(d.x - x) < 5 and abs(d.y - y) < 5 for d in found):
                    raise ValueError(f"Use a clearer view of {item['type']} in targets.csv")
        for name in packs:
            with (dest / f"{name}.npz").open("xb") as file:
                file.write((Path(temp) / f"{name}.npz").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local PNG files, views.csv and targets.csv")
    parser.add_argument("--data", type=Path, default=spil.ROOT / "lokalt" / "work")
    parser.add_argument("--level", choices=("Advanced", "Master"), default="Advanced")
    args = parser.parse_args()
    folder = (spil.ROOT / spil.INDEX[f"Zombie-{args.level}"]["kode"]).parent
    with package(folder) as game:
        build(args.source, args.data / f"zombie_{args.level.lower()}", game)
    print(f"Zombie {args.level} reference files checked.")


if __name__ == "__main__":
    main()
