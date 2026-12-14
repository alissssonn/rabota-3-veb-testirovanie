import argparse
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path


EXPECTED_CASES = 80
REQUIRED_RUNS = 3


def read_totals(junit_file):
    root = ET.parse(junit_file).getroot()
    suites = list(root.iter("testsuite"))
    return {
        name: sum(int(suite.get(name, "0")) for suite in suites)
        for name in ("tests", "failures", "errors", "skipped")
    }


def main():
    parser = argparse.ArgumentParser(description="Run three full stability checks.")
    parser.add_argument("--check-mouse-first", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    started = datetime.now().strftime("%Y%m%d-%H%M%S")
    results = root / "artifacts" / f"stability-{started}"
    results.mkdir(parents=True)
    env = os.environ.copy()
    env.update({
        "BASE_URL": "https://the-internet.herokuapp.com",
        "BROWSER": "firefox",
        "DRAG_BROWSER": "chrome",
        "HEADLESS": "1",
        "FIREFOX_HTTP1": "1",
        "LOGIN_SETTLE_PAGE": "1",
        "LOGIN_TRACE_FILE": str(results / "network.jsonl"),
    })

    print(f"Reports: {results}", flush=True)
    print("Browsers: Firefox; Chrome for the drag-and-drop case.", flush=True)
    if args.check_mouse_first:
        report = results / "mouse-check.html"
        print("Checking the four mouse scenarios before the full suite.", flush=True)
        status = subprocess.run(
            [
                sys.executable, "-m", "pytest", "tests/test_lab06.py",
                "-k", "hover or drag_and_drop", "-v", "--maxfail=0",
                f"--html={report}", "--self-contained-html",
            ],
            cwd=root,
            env=env,
            check=False,
        ).returncode
        if status != 0:
            print("Mouse check failed. The full suite did not start.", flush=True)
            return status

    for run in range(1, REQUIRED_RUNS + 1):
        report = results / f"run-{run}.html"
        junit = results / f"run-{run}.xml"
        print(f"Full run {run}/{REQUIRED_RUNS}", flush=True)
        status = subprocess.run(
            [
                sys.executable, "-m", "pytest", "tests",
                "-v", "--maxfail=0", f"--html={report}",
                "--self-contained-html", f"--junitxml={junit}",
            ],
            cwd=root,
            env=env,
            check=False,
        ).returncode
        if not junit.is_file():
            print(f"Run {run}: pytest did not write the results file.", flush=True)
            return status or 1
        counts = read_totals(junit)
        passed = counts["tests"] - counts["failures"] - counts["errors"] - counts["skipped"]
        print(f"Run {run}: {passed}/{EXPECTED_CASES} passed, {counts}", flush=True)
        if status != 0 or passed != EXPECTED_CASES or counts["tests"] != EXPECTED_CASES:
            print("Series stopped after a full run. See its HTML and network log.", flush=True)
            return status or 1

    print(f"Verified: {REQUIRED_RUNS} consecutive full runs, {EXPECTED_CASES} passed each.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
