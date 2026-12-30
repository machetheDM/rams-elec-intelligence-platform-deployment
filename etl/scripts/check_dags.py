"""Import every DAG file and fail if any errors or defines no DAG.

Run at image build time (docker/Dockerfile.airflow) so that a DAG which cannot
import fails the build in CI, instead of appearing only as an import error in
the Airflow UI of whoever next starts the stack.

    python scripts/check_dags.py <dags-dir>

Importing a DAG file needs no metadata database: it only builds the DAG
object. Module-level code in a DAG must therefore not touch the network or a
database -- this check would catch that too.
"""

import runpy
import sys
import traceback
from pathlib import Path

from airflow.sdk import DAG


def main(dags_dir: str) -> int:
    files = sorted(Path(dags_dir).glob("*.py"))
    if not files:
        print(f"check_dags: no DAG files in {dags_dir}")
        return 1
    failed = False
    for path in files:
        try:
            namespace = runpy.run_path(str(path))
        except Exception:  # noqa: BLE001 -- report every failure, not the first
            print(f"FAIL {path.name}: does not import")
            traceback.print_exc()
            failed = True
            continue
        dag_ids = [v.dag_id for v in namespace.values() if isinstance(v, DAG)]
        if not dag_ids:
            print(f"FAIL {path.name}: imports, but defines no DAG")
            failed = True
        else:
            print(f"ok   {path.name}: {', '.join(dag_ids)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "dags"))
