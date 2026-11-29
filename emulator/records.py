"""Shared CSV output. Formal data (data/sweep.csv, data/depth.csv) needs --formal."""
import csv
import os
import sys

FIELDS = ["test", "n_qubits", "bits", "depth", "shots", "seed", "value", "exact", "threshold", "passes"]
FORMAL_FILES = {os.path.normpath("data/sweep.csv"), os.path.normpath("data/depth.csv")}


def check_out_path(path, formal):
    if os.path.normpath(path) in FORMAL_FILES and not formal:
        sys.exit(f"{path} is the experimental record. Re-run with --formal once the ISEF forms are signed.")


def write_rows(path, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def bits_label(bits):
    return "float64" if bits is None else str(bits)
