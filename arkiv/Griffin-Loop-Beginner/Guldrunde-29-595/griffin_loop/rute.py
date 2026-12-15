"""Read the six movement segments and the calibrated alternatives for 04 → 05."""
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path


# Order, number of game markers, direction, tolerance, minimum interval.
POSTS = {1:(2,-1,10,.65), 2:(2,1,7,.68), 4:(4,-1,7,.49),
         5:(3,1,8,.52), 7:(3,1,8,.52)}

DIGESTS = {
    "til-01.json": "fc0d44ba6b5f76b7d0abcd3d6243fdabf9a6fc48f8dee3c40e4781b5d0137ef8",
    "til-02.json": "301790cff21d9fb33ae595b699f21331df787c8b6d835ad84a374562e92b9b75",
    "til-04.json": "e57cc36ce3d412d174098e71c371f3eb32a967c46868f3e8ed17f9ecaf0e0c0a",
    "til-05-kort-bue.json": "47a36e9fc9f7fd877a30d67eafd1d6438eed6e20d659c36831d3f0360753d182",
    "til-05-kort.json": "630c9784abc677eb80d52cd3f0e7fc4a002a79c162dd98b37ee7f94861355829",
    "til-05-lang.json": "0807d39691c621136639168543b4d4ba62fb8f66deb0371811ee78afa424eec9",
    "til-05-midt-bue.json": "a40cc75b4bdd583c6fcf0965164904c2f78abad3d4dbbdac060b4a19bac90e6e",
    "til-05-midt.json": "174a6f14a228fdad1e8a8df7d7bf76449dde0cf62246f82d30dc63216ae16e7f",
    "til-05.json": "49fd36a5e792a00623d13f9ea6eb5762906cd1a1bd572667461fe44a079161c9",
    "til-07.json": "82bd269160860b7749216afd85e20ef3b10e0cb5f805d9aa138ca167223dc819",
    "til-08.json": "42fa8c37916237e156a8e2ad7fd7d6eec39f6813ea3d6545c3dcfd79f5b4aa06"
}

@dataclass(frozen=True)
class Leg:
    path: object
    seconds: float

def checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Ændret rutegrundlag {path.name}")
    return data

class Route(dict):
    def __init__(self):
        super().__init__()
        self.to5 = {}


def prepare():
    legs = Route()
    folder = Path(__file__).resolve().parents[1] / "legs"
    for name, checksum in DIGESTS.items():
        path = folder / name
        seq = json.loads(checked(path, checksum))
        leg = Leg(path, seq[-1]["t"])
        if name.startswith("til-05-"):
            legs.to5[path.stem[7:]] = leg
        else:
            legs[int(path.stem[4:])] = leg
    return legs
