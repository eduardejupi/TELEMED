# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 3 - data_processing.py
Funzione dataProcessing per la ricerca dei picchi R negli ECG.
"""

import numpy as np


def dataProcessing(data, s, fc=512, B_trend=1.0, q=0.95, C=0.5):
    """
    Elaborazione dei segnali ECG: rimozione trend, ricerca picchi R,
    rimozione picchi spuri.

    Parameters
    ----------
    data : pd.DataFrame
        DataFrame con colonne 'Deriv.1', 'Deriv.2', 'Deriv.3'.
    s : np.array
        Array binario [1,1,0] che indica le derivazioni selezionate.
    fc : float
        Frequenza di campionamento (default 512 Hz).
    B_trend : float
        Banda del trend da rimuovere in Hz (default 1.0 Hz).
    q : float
        Quantile per la soglia della derivata (default 0.95).
    C : float
        Soglia per c_sum (default 0.5).

    Returns
    -------
    x : np.ndarray
        Segnali originali (N, 3).
    x_detrend : np.ndarray
        Segnali senza trend (N, 3).
    R_times_cleaned : np.ndarray
        Tempi dei picchi R dopo pulizia spuri (in secondi).
    vals_cleaned_orig : np.ndarray
        Valori dei picchi nei segnali originali (dopo pulizia).
    vals_cleaned_detrend : np.ndarray
        Valori dei picchi nei segnali detrended (dopo pulizia).
    """

    s = np.array(s)

    # =====================================================================
    # STEP 0: Estrazione valori come numpy array
    # =====================================================================
    x = data.values  # shape (N, 3)
    N = x.shape[0]

    # =====================================================================
    # STEP 1: Rimozione Trend tramite FFT (filtro passa-basso ideale)
    # =====================================================================
    X = np.fft.fftshift(np.fft.fft(x, axis=0))  # FFT + shift (N, 3)

    # Costruzione asse delle frequenze centrato
    if N % 2 == 0:
        freq = np.arange(-N // 2, N // 2) * fc / N
    else:
        freq = np.arange(-(N - 1) // 2, (N - 1) // 2 + 1) * fc / N

    # Filtro passa-basso ideale: mantengo solo |f| <= B_trend
    # (le frequenze basse sono il trend da rimuovere)
    mask_lp = (np.abs(freq) <= B_trend)

    # Azzero le componenti NON nel passabasso (teniamo solo il trend)
    Y = np.zeros_like(X)
    Y[mask_lp, :] = X[mask_lp, :]

    # Anti-trasformata per ottenere il trend nel dominio del tempo
    y_real = np.real(np.fft.ifft(np.fft.ifftshift(Y), axis=0))

    # Segnale senza trend
    x_detrend = x - y_real

    # =====================================================================
    # STEP 2 - Fase 1: Valore assoluto della derivata
    # =====================================================================
    d = np.abs(np.diff(x_detrend, axis=0))  # shape (N-1, 3)

    # =====================================================================
    # STEP 3 - Fase 2: Quantili e array binario c
    # =====================================================================
    q_values = np.quantile(d, q, axis=0)  # quantili per le 3 derivazioni
    c = (d >= q_values).astype(int)  # shape (N-1, 3)

    # =====================================================================
    # STEP 4 - Fase 3: Combinazione sensori e soglia C
    # =====================================================================
    # c_sum = media pesata delle derivazioni selezionate
    S_total = np.sum(s)
    if S_total == 0:
        # Nessuna derivazione selezionata, ritorno vuoto
        return x, x_detrend, np.array([]), np.array([]), np.array([])

    c_sum = np.sum(c * s, axis=1) / S_total  # shape (N-1,)

    # Soglia: z[n] = 1 se c_sum[n] >= C
    z = (c_sum >= C).astype(int)

    # Azzerare primi 5 e ultimi 5 per evitare problemi di bordo
    z[0:5] = 0
    z[-5:] = 0

    # =====================================================================
    # STEP 5 - Fase 4: Ricerca intervalli e massimo
    # =====================================================================
    zd = np.diff(z)
    nmin = np.where(zd == 1)[0]   # inizio intervalli
    nmax = np.where(zd == -1)[0]  # fine intervalli

    # Verifica coerenza nmin e nmax
    if len(nmin) == 0 or len(nmax) == 0:
        return x, x_detrend, np.array([]), np.array([]), np.array([])

    # Se il primo nmax precede il primo nmin, scartalo
    if nmax[0] < nmin[0]:
        nmax = nmax[1:]
    # Se l'ultimo nmin non ha un nmax corrispondente, scartalo
    if len(nmin) > len(nmax):
        nmin = nmin[:len(nmax)]

    # Indici delle derivazioni selezionate
    s_ind = []
    for k in range(len(s)):
        if s[k] > 0.5:
            s_ind.append(k)

    positions = []
    vals = []
    vals_orig = []

    for k in range(len(nmin)):
        imin = nmin[k]
        imax = nmax[k]

        # ESPANSIONE FINESTRA DI RICERCA (150ms per catturare l'intero QRS)
        margin = int(0.15 * fc)
        imin_search = max(0, imin - margin)
        imax_search = min(x_detrend.shape[0], imax + margin)

        # Porzione di segnale detrended nell'intervallo allargato, solo derivazioni selezionate
        xx = x_detrend[imin_search:imax_search, s_ind]

        if xx.shape[0] == 0:
            continue

        # Posizioni dei massimi (in valore assoluto) per ciascuna derivazione (slide p.37)
        jj = np.argmax(np.abs(xx), axis=0)

        # Valori ai massimi per ciascuna derivazione
        vals_jj = xx[jj, np.arange(xx.shape[1])]

        # Sensore con il massimo valore assoluto
        ii = np.argmax(np.abs(vals_jj))
        val_max = vals_jj[ii]  # max abs value with sign
        vals.append(val_max)

        # Valore corrispondente nel segnale originale
        yy = x[imin_search:imax_search, s_ind]
        vals_orig.append(yy[jj[ii], ii])

        # Posizione esatta del picco del sensore dominante (indice globale)
        pp = jj + imin_search
        p_exact = pp[ii]
        positions.append(p_exact)

    vals = np.array(vals)
    vals_orig = np.array(vals_orig)
    R_times = np.array(positions) / fc  # tempi dei picchi in secondi

    if len(R_times) < 2:
        return x, x_detrend, R_times, vals_orig, vals

    # =====================================================================
    # STEP 6 - Fase 5: Rimozione picchi spuri (ITERATIVA)
    # =====================================================================
    # Ripete fino a che non ci sono più coppie troppo vicine
    cleaning = True
    while cleaning:
        cleaning = False
        if len(R_times) < 2:
            break

        RR_int = np.diff(R_times)
        RR_mean = np.median(RR_int)

        to_remove = set()
        k = 0
        while k < len(R_times) - 1:
            if k in to_remove:
                k += 1
                continue
            dist = R_times[k + 1] - R_times[k]
            if dist < 0.5 * RR_mean or dist < 0.25:
                # Elimina il picco con |valore| minore
                if np.abs(vals[k]) < np.abs(vals[k + 1]):
                    to_remove.add(k)
                else:
                    to_remove.add(k + 1)
                    k += 1  # salta il picco appena rimosso
                cleaning = True
            k += 1

        if to_remove:
            keep = [i for i in range(len(R_times)) if i not in to_remove]
            R_times = R_times[keep]
            vals_orig = vals_orig[keep]
            vals = vals[keep]

    R_times_cleaned = R_times
    vals_cleaned_orig = vals_orig
    vals_cleaned_detrend = vals

    return x, x_detrend, R_times_cleaned, vals_cleaned_orig, vals_cleaned_detrend

