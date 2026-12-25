"""Write the per-person table: data/final/people.csv (after import_data.py; run only after analyze.py)."""
import numpy as np
import pandas as pd

from analyze import prepare
from bone_weight import KEYS, PARTS, part_weights
from import_data import RAW, read_ogdb

if __name__ == "__main__":
    df = prepare(pd.read_csv(RAW / "births.csv", dtype={"id": str}), pd.read_csv(RAW / "outcomes.csv", dtype={"id": str}))
    names = read_ogdb().set_index("OGID")
    idx = np.stack(df["idx"])
    parts = part_weights(idx)
    out = pd.DataFrame({"ogdb_id": df["id"], "name": (names["GNAME"] + " " + names["FNAME"]).reindex(df["id"]).to_numpy(),
                        "birth_local": df["birth_local"].dt.strftime("%Y-%m-%d %H:%M"), "famous": df["famous"],
                        "field": df["field"], "country": df["country"], "wikidata": df["wikidata"]})
    for i, p in enumerate(PARTS):
        out[f"lunar_{p}"] = [KEYS[p][k] for k in idx[:, i]]
        out[f"{p}_qian"] = parts[:, i]
    out["total_qian"] = df["weight"]
    path = RAW.parent / "final" / "people.csv"
    out.sort_values("ogdb_id").to_csv(path, index=False, encoding="utf-8-sig")
    print(len(out), "people written to", path.name)
