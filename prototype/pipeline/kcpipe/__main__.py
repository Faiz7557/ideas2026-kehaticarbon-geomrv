"""CLI: python -m kcpipe <step> --aoi bjn|blr|all (TRD §5.3)."""

import argparse
import importlib
import json
import time

from kcpipe import aoi

STEPS = ["fetch", "features", "zones", "carbon", "cost", "model", "targets", "watch", "export", "load"]


def main() -> None:
    p = argparse.ArgumentParser(prog="kcpipe")
    p.add_argument("step", choices=[*STEPS, "all"])
    p.add_argument("--aoi", default="all")
    args = p.parse_args()
    ids = aoi.ids() if args.aoi == "all" else [args.aoi]
    steps = STEPS if args.step == "all" else [args.step]
    for aoi_id in ids:
        a = aoi.load(aoi_id)
        for step in steps:
            t0 = time.time()
            result = importlib.import_module(f"kcpipe.{step}").run(a)
            print(json.dumps({"aoi": aoi_id, "step": step, "s": round(time.time() - t0, 1), "result": result}, default=str))


if __name__ == "__main__":
    main()
