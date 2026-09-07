# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 2 - Parte 2: Web-app aggiornata con dati pseudonimizzati
"""

import streamlit as st
import os
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st. title (" Laboratorio di Telemedicina ")

# --- PATH DIRECTORY (dati pseudonimizzati) ---
directory_path = r"./dati_pseudon"

# --- LETTURA LOOKUP TABLE ---
lookup_table = pd.read_csv(os.path.join(directory_path, "lookup_table.csv"))

# --- LISTA FILE (esclusa la lookup table) ---
files = [f for f in os.listdir(directory_path) if f.endswith('.csv') and f != "lookup_table.csv"]

# --- PARSING DI TUTTI I FILE PER ESTRARRE DATE E CONFIGURAZIONI ---
# Per ogni file pseudonimizzato: S_DATA_ORA_PSEUDONIMO_CONFIG.csv
file_info = []
for f in files:
    filename_no_ext = os.path.splitext(f)[0]
    parts = filename_no_ext.split("_")
    # parts = ['S', '2024-05-17', '11.15.06', 'sMoybfoa', 'C1']
    pseudonym = parts[3]
    date = parts[1]
    config = parts[4]
    file_info.append({
        'filename': f,
        'pseudonym': pseudonym,
        'date': date,
        'config': config
    })

file_info_df = pd.DataFrame(file_info)

# --- CREAZIONE MAPPING PSEUDONIMO -> NOME REALE ---
pseudo_to_name = dict(zip(lookup_table['pseudonym'], lookup_table['patient']))

# Aggiunge la colonna con il nome reale
file_info_df['patient'] = file_info_df['pseudonym'].map(pseudo_to_name)

# --- SIDEBAR: 3 MENU A TENDINA ---

# 1. Seleziona Paziente (nomi reali)
lista_pazienti = sorted(file_info_df['patient'].unique())
selected_paziente = st.sidebar.selectbox("Seleziona Paziente:", lista_pazienti)

# 2. Seleziona Data (filtrata per il paziente scelto)
date_disponibili = sorted(file_info_df[file_info_df['patient'] == selected_paziente]['date'].unique())
selected_data = st.sidebar.selectbox("Seleziona Data:", date_disponibili)

# 3. Seleziona Configurazione (filtrata per paziente + data)
config_disponibili = sorted(
    file_info_df[
        (file_info_df['patient'] == selected_paziente) & 
        (file_info_df['date'] == selected_data)
    ]['config'].unique()
)
selected_config = st.sidebar.selectbox("Seleziona Configurazione:", config_disponibili)

# --- CHECKBOX MOSTRA GRAFICO ---
show_plot = st.sidebar.checkbox("Mostra grafico", value=True)

# --- RICOSTRUZIONE NOME FILE PSEUDONIMIZZATO ---
# Trova il pseudonimo corrispondente al paziente selezionato
name_to_pseudo = dict(zip(lookup_table['patient'], lookup_table['pseudonym']))
pseudonym_sel = name_to_pseudo[selected_paziente]

# Cerca il file che corrisponde alle 3 scelte
matching = file_info_df[
    (file_info_df['patient'] == selected_paziente) &
    (file_info_df['date'] == selected_data) &
    (file_info_df['config'] == selected_config)
]

if matching.empty:
    st.error("⚠️ Nessun file trovato per la combinazione selezionata.")
    st.stop()

selected_file = matching.iloc[0]['filename']

# --- MOSTRA INFORMAZIONI (stile card) ---
st.markdown(f"""
<div style="background-color:#1e1e2f; padding:15px; border-radius:10px; margin-bottom:15px; color:white;">
    <h4 style="margin:0 0 10px 0; color:white;">📋 Dettagli Misura</h4>
    <table style="width:100%; border:none;">
        <tr><td style="border:none; color:white;"><b>👤 Paziente:</b></td><td style="border:none; color:white;">{selected_paziente}</td></tr>
        <tr><td style="border:none; color:white;"><b>📅 Data:</b></td><td style="border:none; color:white;">{selected_data}</td></tr>
        <tr><td style="border:none; color:white;"><b>⚙️ Configurazione:</b></td><td style="border:none; color:white;">{selected_config}</td></tr>
        <tr><td style="border:none; color:white;"><b>📂 File:</b></td><td style="border:none; color:#00d4ff;"><code>{selected_file}</code></td></tr>
    </table>
</div>
""", unsafe_allow_html=True)

# --- LETTURA FILE ---
filename = os.path.join(directory_path, selected_file)
data = pd.read_csv(filename, names=['Deriv.1', 'Deriv.2', 'Deriv.3'])
data = data[0:10000]  # primi 10.000 campioni

# --- FREQUENZA DI CAMPIONAMENTO ---
Fs = 512  # Hz
time = np.arange(len(data)) / Fs  # asse X in secondi

# --- SELEZIONE DERIVAZIONI ---
st.sidebar.write("Selezionare le derivazioni da utilizzare per individuare i complessi QRS")
derivazioni = ['Deriv.1', 'Deriv.2', 'Deriv.3']
selected_derivazioni = st.sidebar.multiselect(
    '',
    derivazioni,
    default=derivazioni
)

# --- SELEZIONE INTERVALLO TEMPORALE ---
start_time, end_time = st.sidebar.slider(
    "Selezionare l'intervallo temporale (s):",
    min_value=float(time[0]),
    max_value=float(time[-1]),
    value=(float(time[0]), float(time[-1])),
    step=0.01
)

# --- FILTRO DATI PER INTERVALLO TEMPORALE ---
mask = (time >= start_time) & (time <= end_time)
time_interval = time[mask]
data_interval = data[mask]

# --- MOSTRA GRAFICO SOLO SE CHECKBOX ATTIVA ---
if show_plot:
    st.subheader("Andamenti segnali ECG")  # subtitle sopra il grafico

    # --- COLORI FISSI PER DERIVAZIONI ---
    color_map = {
        'Deriv.1': 'red',
        'Deriv.2': 'blue',
        'Deriv.3': 'green'
    }

    # --- CREAZIONE FIGURA PLOTLY ---
    fig = go.Figure()

    for deriv in selected_derivazioni:
        fig.add_trace(
            go.Scatter(
                x=time_interval,
                y=data_interval[deriv],
                mode='lines',
                name=deriv,
                line=dict(color=color_map[deriv])
            )
        )

    # Aggiornamento layout: griglia, titolo, assi, interattività
    fig.update_layout(
        title=f"Grafico dei primi 10.000 campioni - Paziente {selected_paziente}",
        xaxis_title='Tempo (s)',
        yaxis_title='Valore',
        legend_title='Derivate',
        plot_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False)
    )

    # --- MOSTRA GRAFICO IN STREAMLIT ---
    st.plotly_chart(fig, use_container_width=True)
