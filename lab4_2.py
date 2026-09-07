# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 4 - Parte 2: Cifratura dell'intero database pseudonimizzato.
Script standalone (non Streamlit), da eseguire una sola volta.
"""

import os
import numpy as np
import pandas as pd
import hashlib
from utilities.encryption import cryptoSystem

# --- PASSWORD E CHIAVE SEGRETA ---
pwd = "telemedicina2025"
hash_object = hashlib.sha256(pwd.encode())
hex_hash = hash_object.hexdigest()
secretKey = int(hex_hash, 16)

print("Password:", pwd)
print("Secret Key (primi 20 char):", str(secretKey)[:20], "...")

# --- PATH ---
path_in = r"./dati_pseudon"
path_out = r"./dati_encr"

# Crea la cartella di output se non esiste
if not os.path.exists(path_out):
    os.makedirs(path_out)

# --- ITERAZIONE SU TUTTI I FILE CSV (inclusa lookup_table.csv) ---
files = [f for f in os.listdir(path_in) if f.endswith('.csv')]

print(f"\nFile da cifrare: {len(files)}")

for f in files:
    file_path = os.path.join(path_in, f)
    
    # Inizializza/Resetta il cifratore per ogni file
    system = cryptoSystem(secretKey)
    
    # Leggi il file
    df_in = pd.read_csv(file_path, header=None)
    Ns = df_in.shape[0]
    Nc = df_in.shape[1]
    
    # Cifratura cella per cella
    list_enc = []
    for i in range(Ns):
        row_in = df_in.iloc[i].values
        row_out = []
        for k in range(Nc):
            inp = str(row_in[k])
            encr = system.encrypt(inp)
            row_out.append(encr)
        list_enc.append(row_out)
    
    array_enc = np.array(list_enc)
    
    # Converti in DataFrame e salva
    df_out = pd.DataFrame(array_enc)
    fileout = os.path.join(path_out, f)
    df_out.to_csv(fileout, index=False, header=False)
    
    print(f"  Cifrato: {f} ({Ns} righe x {Nc} colonne)")

print("\nCifratura completata! File salvati in:", path_out)
