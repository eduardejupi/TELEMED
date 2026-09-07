# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 4 - Parte 5: Calcolo hash per la verifica dell'integrità dei file cifrati.
Script standalone (non Streamlit), da eseguire una sola volta.
"""

import os
import hashlib
import pandas as pd


def hash_csv_file(file_path):
    hasher = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


# --- PATH ---
path_encr = r"./dati_encr"

# --- CALCOLO HASH PER OGNI FILE ---
hash_results = []

files = [f for f in os.listdir(path_encr) if f.endswith('.csv') and f != 'hash_lookup.csv']

for f in files:
    file_path = os.path.join(path_encr, f)
    file_hash = hash_csv_file(file_path)
    hash_results.append({'nome file': f, 'hash': file_hash})
    print(f"  {f}: {file_hash[:16]}...")

# --- SALVATAGGIO HASH LOOKUP TABLE ---
df = pd.DataFrame(hash_results)
path_out = os.path.join(path_encr, "hash_lookup.csv")
df.to_csv(path_out, index=False)

print(f"\nHash lookup table salvata in: {path_out}")
print(df.to_string(index=False))
