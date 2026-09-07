# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 2 - Parte 1: Pseudonimizzazione dei file ECG
Script standalone (non Streamlit), da eseguire una sola volta.
"""

import os
import pandas as pd
import numpy as np
import string

# --- PATH ---
path_in = r"./dati"
path_out = r"./dati_pseudon"

# Crea la cartella di output se non esiste
if not os.path.exists(path_out):
    os.makedirs(path_out)

# --- LISTE PER LA LOOK-UP TABLE ---
patients = []
pseudonyms = []

# --- LUNGHEZZA PSEUDONIMO ---
len_string = 8

# --- ITERAZIONE SUI FILE ---
files = os.listdir(path_in)

for f in files:
    # Parsing del nome: S_2024-05-17_11.15.06_NOME_C1.csv
    filename_no_ext = os.path.splitext(f)[0]  # rimuove .csv
    parts = filename_no_ext.split("_")
    
    # parts = ['S', '2024-05-17', '11.15.06', 'NOME', 'C1']
    s_prefix = parts[0]    # 'S'
    date = parts[1]        # data misura
    time = parts[2]        # ora misura
    patient = parts[3]     # nome paziente
    config = parts[4]      # configurazione
    
    # Controlla se il paziente è già stato pseudonimizzato
    if patient in patients:
        pseudonym = pseudonyms[patients.index(patient)]
        print("patient", patient, "exists with pseudonym " + pseudonym)
    else:
        # Genera un nuovo pseudonimo casuale di 8 lettere
        pseudonym = ''
        for k in range(len_string):
            random_char = np.random.choice(list(string.ascii_letters))
            pseudonym = pseudonym + random_char
        patients.append(patient)
        pseudonyms.append(pseudonym)
        print("patient", patient, "added with pseudonym " + pseudonym)
    
    # Costruzione del nuovo nome file: S_DATA_ORA_PSEUDONIMO_CONFIG.csv
    filename_out = s_prefix + '_' + date + '_' + time + '_' + pseudonym + '_' + config + '.csv'
    
    # Copia del file originale con il nuovo nome nella cartella di output
    filepath_in = os.path.join(path_in, f)
    filepath_out = os.path.join(path_out, filename_out)
    
    with open(filepath_in, 'rb') as src, open(filepath_out, 'wb') as dst:
        dst.write(src.read())
    
    print("  File copiato:", f, "->", filename_out)

# --- CREAZIONE E SALVATAGGIO LOOK-UP TABLE ---
look_up = np.array([patients, pseudonyms]).T
df = pd.DataFrame(look_up, columns=["patient", "pseudonym"])
fileout_df = os.path.join(path_out, "lookup_table.csv")
df.to_csv(fileout_df, index=False, header=True)

print("\n--- Look-up table ---")
print(df)
print("\nLook-up table salvata in:", fileout_df)
print("Pseudonimizzazione completata!")
