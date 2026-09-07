# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 3 - Web-app con elaborazione segnali ECG, ricerca picchi R,
        intervalli R-R e frequenza cardiaca istantanea (BPM).
"""

import streamlit as st
import os
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utilities.data_processing import dataProcessing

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

# --- SIDEBAR: NUOVI CONTROLLI LAB 3 ---
st.sidebar.markdown("---")
st.sidebar.subheader("Visualizzazione segnale")

# Radio: Con / Senza trend
trend_option = st.sidebar.radio("Mostra segnali:", ["Con trend", "Senza trend"], index=1)

# Checkbox: grafici R-R e BPM
show_rr = st.sidebar.checkbox("Mostra grafico Intervalli R-R", value=True)
show_bpm = st.sidebar.checkbox("Mostra grafico BPM", value=True)

# --- CHECKBOX MOSTRA GRAFICO ECG ---
show_plot = st.sidebar.checkbox("Mostra grafico ECG", value=True)

# --- RICOSTRUZIONE NOME FILE PSEUDONIMIZZATO ---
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

# --- FREQUENZA DI CAMPIONAMENTO ---
Fs = 512  # Hz
time = np.arange(len(data)) / Fs  # asse X in secondi

# --- SELEZIONE DERIVAZIONI ---
st.sidebar.markdown("---")
st.sidebar.write("Selezionare le derivazioni da utilizzare per individuare i complessi QRS")
derivazioni = ['Deriv.1', 'Deriv.2', 'Deriv.3']
selected_derivazioni = st.sidebar.multiselect(
    '',
    derivazioni,
    default=derivazioni
)

# --- COSTRUZIONE ARRAY BINARIO s ---
s = np.array([1 if d in selected_derivazioni else 0 for d in derivazioni])

# --- ELABORAZIONE DATI CON CACHING ---
@st.cache_data
def run_processing(file_key, _data, s_tuple, fc, B_trend, q_val, C_val):
    """Wrapper con cache per dataProcessing. file_key garantisce invalidazione cache."""
    s_arr = np.array(s_tuple)
    return dataProcessing(_data, s_arr, fc=fc, B_trend=B_trend, q=q_val, C=C_val)

# Converti s in tupla per renderlo hashable dalla cache
s_tuple = tuple(s.tolist())

if np.sum(s) == 0:
    st.warning("⚠️ Seleziona almeno una derivazione per l'analisi.")
    st.stop()

x, x_detrend, R_times_cleaned, vals_cleaned_orig, vals_cleaned_detrend = \
    run_processing(selected_file, data, s_tuple, Fs, 1.0, 0.95, 0.5)

# --- SELEZIONE INTERVALLO TEMPORALE ---
st.sidebar.markdown("---")
start_time, end_time = st.sidebar.slider(
    "Selezionare l'intervallo temporale (s):",
    min_value=float(time[0]),
    max_value=float(time[-1]),
    value=(float(time[0]), min(4.0, float(time[-1]))),
    step=0.01
)

# --- FILTRO DATI PER INTERVALLO TEMPORALE ---
mask = (time >= start_time) & (time <= end_time)
time_interval = time[mask]

# Scegli segnali originali o detrended in base al radio
if trend_option == "Con trend":
    signal_data = x
    peaks_vals = vals_cleaned_orig
else:
    signal_data = x_detrend
    peaks_vals = vals_cleaned_detrend

signal_interval = signal_data[mask, :]

# --- FILTRO PICCHI NELLA FINESTRA TEMPORALE ---
if len(R_times_cleaned) > 0:
    peaks_mask = (R_times_cleaned >= start_time) & (R_times_cleaned <= end_time)
    R_times_window = R_times_cleaned[peaks_mask]
    peaks_vals_window = peaks_vals[peaks_mask]
else:
    R_times_window = np.array([])
    peaks_vals_window = np.array([])

# --- CALCOLO INTERVALLI R-R E BPM NELLA FINESTRA ---
if len(R_times_window) >= 2:
    RR_intervals = np.diff(R_times_window)
    BPM_values = 60.0 / RR_intervals
    RR_times_mid = (R_times_window[:-1] + R_times_window[1:]) / 2  # tempi medi tra picchi
else:
    RR_intervals = np.array([])
    BPM_values = np.array([])
    RR_times_mid = np.array([])

# --- STATISTICHE ---
st.subheader("📊 Statistiche nella finestra temporale selezionata")

if len(RR_intervals) > 0:
    col1, col2, col3 = st.columns(3)
    col1.metric("Media R-R (s)", f"{np.mean(RR_intervals):.3f}")
    col2.metric("Min R-R (s)", f"{np.min(RR_intervals):.3f}")
    col3.metric("Max R-R (s)", f"{np.max(RR_intervals):.3f}")

    col4, col5, col6 = st.columns(3)
    col4.metric("Media BPM", f"{np.mean(BPM_values):.1f}")
    col5.metric("Min BPM", f"{np.min(BPM_values):.1f}")
    col6.metric("Max BPM", f"{np.max(BPM_values):.1f}")
else:
    st.info("Nessun picco R-R trovato nella finestra temporale selezionata. Prova ad allargare l'intervallo.")

# =====================================================================
# GRAFICO 1: ECG con picchi R
# =====================================================================
if show_plot:
    st.subheader("Andamenti segnali ECG")

    color_map = {
        'Deriv.1': 'red',
        'Deriv.2': 'blue',
        'Deriv.3': 'green'
    }

    fig_ecg = go.Figure()

    # Tracce ECG
    for i, deriv in enumerate(derivazioni):
        if deriv in selected_derivazioni:
            fig_ecg.add_trace(
                go.Scatter(
                    x=time_interval,
                    y=signal_interval[:, i],
                    mode='lines',
                    name=deriv,
                    line=dict(color=color_map[deriv])
                )
            )

    # Picchi R (pallini neri)
    if len(R_times_window) > 0:
        fig_ecg.add_trace(
            go.Scatter(
                x=R_times_window,
                y=peaks_vals_window,
                mode='markers',
                name='Picchi R',
                marker=dict(color='black', size=8, symbol='circle'),
                showlegend=True
            )
        )

    trend_label = "con trend" if trend_option == "Con trend" else "senza trend"
    fig_ecg.update_layout(
        title=f"ECG ({trend_label}) - Paziente {selected_paziente}",
        xaxis_title='Tempo (s)',
        yaxis_title='Valore',
        legend_title='Derivate',
        plot_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False)
    )

    st.plotly_chart(fig_ecg, use_container_width=True)

# =====================================================================
# GRAFICO 2: Intervalli R-R
# =====================================================================
if show_rr and len(RR_intervals) > 0:
    st.subheader("Intervalli R-R")

    fig_rr = go.Figure()
    fig_rr.add_trace(
        go.Scatter(
            x=RR_times_mid,
            y=RR_intervals,
            mode='lines+markers',
            name='R-R interval',
            line=dict(color='purple', width=2),
            marker=dict(size=5)
        )
    )
    fig_rr.update_layout(
        title="Andamento Intervalli R-R",
        xaxis_title='Tempo (s)',
        yaxis_title='Intervallo R-R (s)',
        plot_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False)
    )
    st.plotly_chart(fig_rr, use_container_width=True)

# =====================================================================
# GRAFICO 3: BPM
# =====================================================================
if show_bpm and len(BPM_values) > 0:
    st.subheader("Frequenza Cardiaca Istantanea (BPM)")

    fig_bpm = go.Figure()
    fig_bpm.add_trace(
        go.Scatter(
            x=RR_times_mid,
            y=BPM_values,
            mode='lines+markers',
            name='BPM',
            line=dict(color='darkorange', width=2),
            marker=dict(size=5)
        )
    )
    fig_bpm.update_layout(
        title="Frequenza Cardiaca Istantanea",
        xaxis_title='Tempo (s)',
        yaxis_title='BPM',
        plot_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='lightgrey', zeroline=False)
    )
    st.plotly_chart(fig_bpm, use_container_width=True)
