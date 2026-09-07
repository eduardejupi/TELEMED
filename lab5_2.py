# -*- coding: utf-8 -*-
"""
Created on Wed Oct  1 16:04:00 2025

@author: eduar

Lab 5 - Parte 2: Autenticazione DH-EKE completa (con cifratura).
Script standalone (non Streamlit).
"""

import numpy as np
import hashlib
from utilities.encryption import cryptoSystem


# =====================================================================
# CLASSE CLIENT (con cifratura)
# =====================================================================
class client():
    def __init__(self):
        self.g = 5                  # small integer known to client and server
        self.p = 7919               # prime number known to client and server
        #self.p = 4294967291        # largest prime less than 2**32
        self.aClient = np.random.randint(10, 99)   # secret of the client
        self.rc = 0                 # intermediate variable
        self.KeyClient = 0          # secret key common to client and server
        self.nonceClient = np.random.randint(10000, 99000)

    def client1(self, secretKeyPwd):
        self.rc = (self.g ** self.aClient) % self.p
        # Istanzia il cifratore con la chiave derivata dalla password
        self.CS = cryptoSystem(secretKeyPwd)
        self.CS.reset()
        # Cifra g, p, rc nell'ordine (senza reset tra l'una e l'altra)
        encr_g = self.CS.encrypt(str(self.g))
        encr_p = self.CS.encrypt(str(self.p))
        encr_rc = self.CS.encrypt(str(self.rc))
        return encr_g, encr_p, encr_rc

    def client2(self, encr_rs):
        # Decifra rs (senza reset)
        rs_str = self.CS.decrypt(encr_rs)
        rs = int(rs_str)
        # Calcola la chiave segreta K_c
        self.KeyClient = (rs ** self.aClient) % self.p
        # Cambia la chiave del cifratore alla chiave finale K
        self.CS.seed = self.KeyClient
        self.CS.reset()
        # Cifra il nonce del client
        encr_nonce = self.CS.encrypt(str(self.nonceClient))
        return encr_nonce

    def client3(self, encr_nonces):
        self.CS.reset()
        nonces = self.CS.decrypt(encr_nonces)
        strNonceClient = str(self.nonceClient)
        if strNonceClient in nonces:
            print('The server correctly deciphered the client nonce, thus the server is authenticated')
            nonce_server = nonces.replace(strNonceClient, "")
            encr_nonce_server = self.CS.encrypt(nonce_server)
        else:
            print('The server is NOT authenticated')
            encr_nonce_server = ""
        return encr_nonce_server


# =====================================================================
# CLASSE SERVER (con cifratura)
# =====================================================================
class server():
    def __init__(self):
        self.g = 0                  # small integer sent to server by client
        self.p = 0                  # prime number sent to server by client
        self.bServer = np.random.randint(10, 99)   # secret of the server
        self.rs = 0                 # intermediate variable
        self.KeyServer = 0          # secret key common to client and server
        self.nonceServer = np.random.randint(10000, 99000)

    def server1(self, secretKeyPwd, encr_g, encr_p, encr_rc):
        # Istanzia il cifratore con la chiave derivata dalla password
        self.CS = cryptoSystem(secretKeyPwd)
        self.CS.reset()
        # Decifra g, p, rc nell'ordine (senza reset tra l'una e l'altra)
        self.g = int(self.CS.decrypt(encr_g))
        self.p = int(self.CS.decrypt(encr_p))
        rc = int(self.CS.decrypt(encr_rc))
        # Calcola rs e la chiave segreta K_s
        self.rs = (self.g ** self.bServer) % self.p
        self.KeyServer = (rc ** self.bServer) % self.p
        # Cifra rs (senza reset dopo la decifrazione)
        encr_rs = self.CS.encrypt(str(self.rs))
        # Cambia la chiave del cifratore alla chiave finale K
        self.CS.seed = self.KeyServer
        self.CS.reset()
        return encr_rs

    def server2(self, encr_nonce_client):
        nonce_client = self.CS.decrypt(encr_nonce_client)
        self.CS.reset()
        encr_nonces = self.CS.encrypt(str(self.nonceServer) + nonce_client)
        return encr_nonces

    def server3(self, encr_nonce_client):
        nonce_decrypted = self.CS.decrypt(encr_nonce_client)
        if str(self.nonceServer) in nonce_decrypted:
            print('The client correctly deciphered the server nonce, thus the client is authenticated')
            print(nonce_decrypted)
        else:
            print('The client is NOT authenticated')
        return


# =====================================================================
# MAIN
# =====================================================================

# --- PASSWORD E CHIAVE SEGRETA ---
password = "qualesaramai"
hash_object = hashlib.sha256(password.encode())
hex_hash = hash_object.hexdigest()
secretKeyPwd = int(hex_hash, 16)

print("Password:", password)
print("Secret Key (primi 20 char):", str(secretKeyPwd)[:20], "...")
print()

# --- STEP 1: Client invia g, p, rc cifrati ---
c = client()
encr_g, encr_p, encr_rc = c.client1(secretKeyPwd)
print('Encrypted g = ', encr_g)
print('Encrypted p = ', encr_p)
print('Encrypted r_c = ', encr_rc)
print()

# --- STEP 2: Server decifra, calcola rs, K_s, invia rs cifrato ---
s = server()
encr_rs = s.server1(secretKeyPwd, encr_g, encr_p, encr_rc)
print('Encrypted r_s = ', encr_rs)
print("The secret key K_s of the server is ", s.KeyServer)
print()

# --- STEP 3: Client decifra rs, calcola K_c, invia nonce cifrato ---
nonce_client_encr = c.client2(encr_rs)
print("The secret key K_c of the client is ", c.KeyClient)
print('K_c == K_s ?', c.KeyClient == s.KeyServer)
print('The nonce generated by the client is ', c.nonceClient)
print('The encrypted nonce generated by the client is ', nonce_client_encr)
print()

# --- STEP 4.1-4.2: Server decifra nonce, invia nonces cifrati ---
nonce_server_encr = s.server2(nonce_client_encr)
print('The nonce generated by the server is ', s.nonceServer)
print('The encrypted nonces are ', nonce_server_encr)
print()

# --- STEP 4.3: Client verifica server e invia nonce server cifrato ---
nonce_server_from_client = c.client3(nonce_server_encr)
print('The server nonce encrypted by the client is ', nonce_server_from_client)
print()

# --- STEP 4.4: Server verifica client ---
s.server3(nonce_server_from_client)
