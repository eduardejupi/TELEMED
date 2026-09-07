# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar
"""

import streamlit as st
import os
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st. title (" Laboratorio di Telemedicina ")

# --- PATH DIRECTORY ---
directory_path = r"./dati"
st.write("Path:", directory_path)

# --- LISTA FILE ---
files = os.listdir(directory_path)
selected_file = st.sidebar.selectbox('Selezionare il file da visualizzare:', files, index=0)

# --- CHECKBOX MOSTRA GRAFICO (SOTTO SELEZIONE FILE, NELLA SIDEBAR) ---
show_plot = st.sidebar.checkbox("Mostra grafico", value=True)

st.write('File selezionato:', selected_file)

# --- FILE NAME SEPARATION ---
filename_no_ext = os.path.splitext(selected_file)[0]
parts = filename_no_ext.split("_")

try:
    data_misura = parts[1]
    paziente = parts[3]
    configurazione = parts[4]
    
    st.write("Nome paziente:", paziente)
    st.write("Data misura:", data_misura)
    st.write("Configurazione:", configurazione)
except IndexError:
    st.write("⚠️ Il nome del file non è nel formato atteso (S_data_ora_paziente_config)")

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
        title=f"Grafico dei primi 10.000 campioni - Paziente {paziente}",
        xaxis_title='Tempo (s)',
        yaxis_title='Valore',
        legend_title='Derivate',
        plot_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False)
    )

    # --- MOSTRA GRAFICO IN STREAMLIT ---
    st.plotly_chart(fig, use_container_width=True)
