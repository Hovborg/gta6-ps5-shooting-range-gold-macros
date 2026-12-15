"""Load the recorded legs and the alternatives selected by the minimap."""
import json
from pathlib import Path
from .rute import Leg, checked

DIGESTS = {
    "til-1.json": "70f144ed9ad8ba24e07d809dec9a4319872ecc4f33a709c4de21acd1dd1f0bcd",
    "til-2.json": "e771ed91b9a9b3c50f196a8d89aedffe67a1e54f4a2fd3e8d10e22f7b3fdfa7c",
    "til-3.json": "b6ff234714102795f89e02655f4940ea4b10cdbeb70d33b0b3d872dcc1490d35",
    "til-4.json": "1540c2df9082870407cb4a74bfb9723fba64605644421d2bd9545a709ec75460",
    "til-7.json": "619de1667bc6b27050be6ad27de0a0a378a4b49127b8a089f4b5e98decb2d97c",
    "til-8.json": "3766b7ab28a6d4e572e3eeeb1050e6ac2141ff82d7075a5eb80d93175725a7c8",
    "til-bred3.json": "848f0ed209759fad0abbee4dd0a1c7f3508154848ad1c8680b90b9a97c9f60e6",
    "til-dyb4.json": "eeeaf427d5d388275e79cb615d3901a5bdcdaaef8e812666e206c3183bfaade0",
    "til-ind2.json": "4767ae6302a285a95243dac4c398b0a3dfcced422aa4a4730042a54182cf53e0",
    "til-ind3.json": "573a42bab1078301e82f72f90ea4cf8aa7ffedc0b5abe5750ffc135d7dc66b93",
    "til-ind3b.json": "d72704e0fa5f3f5d1cb2bb18932edbe51a09c03c0933e0b9579455132b2eed16",
    "til-ind4.json": "1432aea6f03b9110ccd003579ec0aac1dd590833ecf5d40962c82c25e7de166a",
    "til-ind4b.json": "43a6c4081144abbd59ae99cf094332f20071d4079145fb66bdb0bbd94304bf19",
    "til-ind7.json": "e2167370333ac2ed888b9b9d15756bf81a374973e4d5e8c6fc5446bb7ee4ff43",
    "til-ind7b.json": "2ac0f607fe4af4a9b34fbcc0faabbcee661ab4c488edb944a02c37ecf24b4d7b",
    "til-kort-bue.json": "47a36e9fc9f7fd877a30d67eafd1d6438eed6e20d659c36831d3f0360753d182",
    "til-kort.json": "630c9784abc677eb80d52cd3f0e7fc4a002a79c162dd98b37ee7f94861355829",
    "til-kort3.json": "98f5666a839cc1d7edbaa38307481b56ae20b4c46e6255072388005a6b28b1a9",
    "til-lang-bue.json": "f90b50ac1bfcaa5ce84e00cca5a258232c7525c6201abb170dc27b819016b188",
    "til-lang.json": "0807d39691c621136639168543b4d4ba62fb8f66deb0371811ee78afa424eec9",
    "til-midt-bue.json": "a40cc75b4bdd583c6fcf0965164904c2f78abad3d4dbbdac060b4a19bac90e6e",
    "til-midt.json": "174a6f14a228fdad1e8a8df7d7bf76449dde0cf62246f82d30dc63216ae16e7f",
    "til-ny1.json": "fc0d44ba6b5f76b7d0abcd3d6243fdabf9a6fc48f8dee3c40e4781b5d0137ef8",
    "til-sving4.json": "500c02c9dc54dec4b960d9fd7db58c0de3de7031300d24a2a6b1bd073fab63ee",
    "til-ud7.json": "0dda52af93106806c4372955c330059cdeb8325afd2204499b9318c56374d5f3",
    "til-vaeg3.json": "4ede6544836bc6bf2ffffb02c4f18c6e4eb3cf1963b2845632c5e4e825476d5e"
}


def prepare():
    legs = {}
    folder = Path(__file__).resolve().parents[1] / "legs"
    for filename, digest in DIGESTS.items():
        path = folder / filename
        seq = json.loads(checked(path, digest))
        key = path.stem[4:]
        legs[int(key) if key.isdigit() else key] = Leg(path, seq[-1]["t"])
    return legs
