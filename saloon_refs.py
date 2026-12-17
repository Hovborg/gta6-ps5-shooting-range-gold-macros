"""Build the five local Saloon reference packs from labelled 720p player captures."""
import argparse
import csv
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np

import spil
from motor.loop_player import package


def read(folder, name, size=None):
    image = cv.imread(str(folder / name))
    if image is None or size and image.shape[:2] != size:
        raise ValueError(f"Check file and dimensions of {name}")
    return image


def digits(src):
    def crop(name, shape=None):
        return read(src, name, shape).min(2)

    return {
        "salo_tal": {f"t{i}": cv.resize(crop(f"score-{i}.png"), (14, 22), interpolation=cv.INTER_AREA)
                     for i in range(10)},
        "spilur": {"t": np.stack([crop(f"clock-{i}.png", (18, 10)) for i in range(10)])},
        "patroner": {str(i): crop(f"ammo-{i}.png", (22, 22)) for i in range(7)},
    }


def pose(model, target, pixel):
    """Align the annotated face centre with its known position on the facade."""
    v = np.zeros(2)
    for _ in range(7):
        error = np.subtract(model.skaerm(target, v), pixel)
        v += error / 719.
    if np.linalg.norm(np.subtract(model.skaerm(target, v), pixel)) > 1:
        raise ValueError("Check the face coordinates")
    return v


def build(src, dest, game):
    view = import_module(game.__package__ + ".kantvinkel")
    slots = import_module(game.__package__ + ".kantplads")
    screens = import_module(game.__package__ + ".screens")
    model = screens.Model()
    packs = digits(src)
    edges = {}
    totals = np.zeros((3, view.H, view.B), np.float32)
    with (src / "slots.csv").open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    # Fixed slots anchor the camera. Moving targets are matched only after alignment.
    for index, row in enumerate(sorted(rows, key=lambda x: x["slot"].startswith("b"))):
        label = row["slot"]
        x, y = float(row["x"]), float(row["y"])
        if not (32 <= x < 1248 and 32 <= y < 656):
            raise ValueError(f"Check centre for {label}")
        frame = read(src, row["file"], (720, 1280))
        slot = label.removeprefix("empty-")
        if slot in slots.STED:
            key = f"tom_{slot}_{index}" if label.startswith("empty-") else f"pl_{slot}"
            anchor = slots.STED[slot]
            v = pose(model, anchor, (x, y))
            anchor = slots.KantPladser.vent(slot, v)
            v = pose(model, anchor, (x, y))
            p, q, weight = view.fold_ud(frame, v, model)
            totals += np.stack((p * weight, q * weight, weight))
        elif label in {f"b{i}" for i in slots.BANE}:
            key = label + "_"
            p, q, w = totals
            alignment = view.Vinkel(dict(p=p/np.maximum(w, 1), q=q/np.maximum(w, 1), w=w))
            v, _ = alignment.vinkel(frame, model)
            if v is None:
                raise ValueError(f"Cannot align {label}. Add more fixed views.")
            anchor = model.hjem((x, y), v)
        else:
            raise ValueError(f"Unknown slot {label}")
        if key in edges:
            raise ValueError(f"Duplicate target {label}")
        left, top, right, bottom = slots.KantPladser.boks(slot)
        offset = np.array([[1., 0, anchor[0]+left], [0, 1., anchor[1]+top], [0, 0, 1.]])
        chip = cv.warpPerspective(frame, model.H(v) @ offset, (right-left, bottom-top),
                                  flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP)
        p, q = slots.felt(chip)
        mask = np.zeros_like(p)
        cv.ellipse(mask, (-left, (bottom-top)//2), (-left-3, (bottom-top)//2-2), 0, 0, 360, 1, -1)
        edges[key] = np.stack((p, q, mask))
    packs["salo_kant"] = dict(screens.targets(edges))
    p, q, w = totals
    packs["salo_facade"] = dict(p=p/np.maximum(w, 1), q=q/np.maximum(w, 1), w=w)
    # Test the generated packs with the actual reader before installing them.
    for name in packs:
        if (dest / f"{name}.npz").exists():
            raise FileExistsError(f"{name}.npz exists. Choose a new --data directory.")
    with TemporaryDirectory() as temp:
        for name, pack in packs.items():
            np.savez_compressed(Path(temp) / f"{name}.npz", **pack)
        game.References(dest, Path(temp))
        for name in packs:
            with (dest / f"{name}.npz").open("xb") as file:
                file.write((Path(temp) / f"{name}.npz").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local crops, screenshots and slots.csv")
    parser.add_argument("--data", type=Path, default=spil.ROOT / "lokalt" / "work")
    args = parser.parse_args()
    folder = (spil.ROOT / spil.INDEX["Saloon-Advanced"]["kode"]).parent
    dest = args.data / "saloon_advanced"
    with package(folder) as game:
        build(args.source, dest, game)
    print("Saloon Advanced reference files checked.")


if __name__ == "__main__":
    main()
