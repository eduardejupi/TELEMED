# -*- coding: utf-8 -*-
"""
encryption.py includes the following class definitions:
    - Xorshift64
    - cryptoSystem

"""
import hashlib


class Xorshift64():
    def __init__(self, seed):
        self.state = seed

    def next(self):
        # Xorshift algorithm
        # 0xFFFFFFFFFFFFFFFF is 2**64 = 18 446 744 073 709 551 616 (18 *10^(18))
        x = self.state & 0xFFFFFFFFFFFFFFFF # get in any case the first 64 bits of the seed, even if the input is an integer with more than 64 bits 
        x ^= (x << 13) & 0xFFFFFFFFFFFFFFFF
        x ^= (x >> 7) & 0xFFFFFFFFFFFFFFFF
        x ^= (x << 17) & 0xFFFFFFFFFFFFFFFF
        self.state = x
        return x

    def genSequenceOfBytes(self,length):
        """ length is the number of random bytes that are generated"""
        out = []
        bits_per_byte = 8
        for k in range(length):
            outk = 0
            for i in range(bits_per_byte):
                a = self.next()
                self.state = a
                b=a%2 # last bit of the state
                outk = outk+b*2**i 
            out.append(outk)# outk is an integer between 0 and 255
        return out
    
class cryptoSystem():
    def __init__(self, seed):
        self.seed = seed # seed or secret key of the system
        self.cipher = Xorshift64(self.seed)
        self.cipher.state = self.seed
        self.char_set = ['A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P']
        self.num_bits = 4 # half a byte = np.log2(len(self.char_set))
        self.num_char = 2 # 8/self.num_bits
    def reset(self):
        self.cipher.state = self.seed
    def encrypt(self,clear_text):        
        clear_text_bytes = clear_text.encode('utf-16')# list of bytes
        clear_text_int = list(clear_text_bytes)# list of integers
        NumBytes = len(clear_text_int)
        randomSeq = self.cipher.genSequenceOfBytes(NumBytes)
        str_encrypted=''# empty string
        for k in range(NumBytes):
            encr_int = clear_text_int[k]^randomSeq[k]# xor between integers, the output is an integer
            bits = '{0:08b}'.format(encr_int)# from integer to 8 bits, it is a string
            for i in range(self.num_char):
                bin_str = bits[i*self.num_bits:(i+1)*self.num_bits]# 2 bits
                ikk = int(bin_str, 2)
                c = self.char_set[ikk]
            #c = chr(encr_int)# character corresponding to the integer
                str_encrypted = str_encrypted+c# string, sequence of characters
        return str_encrypted # output type is string
    def decrypt(self,str_encr):# the input is a string
        NumChars = len(str_encr)# number of characters belonging to self.char_set
        NumBytes = NumChars//self.num_char
        encr = []# empty list of integers
        for k in range(NumBytes):
            c1 = str_encr[2*k]# first character of the couple
            c2 = str_encr[2*k+1]# second character of the couple
            i1 = self.char_set.index(c1)# index of the first character
            i2 = self.char_set.index(c2)# index of the second character
            ii = i1*16+i2# create the integer between 0 and 255 (8 bits)
            encr.append(ii)
            
        randomSeq = self.cipher.genSequenceOfBytes(NumBytes)
        decr = []# list of integers
        for k in range(NumBytes):
            intgr = encr[k] # index of character str_encr[k]
            decr.append(intgr^randomSeq[k])# xor between integers, the output is an integer        
        decr_bytes = bytes(decr)# back to bytes
        try:
            decr_string = decr_bytes.decode('utf-16')# back to utf-16 string
        except UnicodeDecodeError:
            print('UTF-16 Decoding failed: check the password')
            decr_string = ''
        return decr_string # string
def hash_file(file_path, algorithm='sha256', chunk_size=8192):
    # Create a hash object based on the specified algorithm
    hash_obj = hashlib.new(algorithm)
    
    # Open the file in binary read mode
    with open(file_path, 'rb') as file:
        while chunk := file.read(chunk_size):  # Read the file in chunks
            hash_obj.update(chunk)  # Update the hash object with the chunk
    
    # Return the hexadecimal digest of the hash
    return hash_obj.hexdigest()
    
# text = 'aiuto!'
# print(text)
# xx = cryptoSystem(1234)
# xx.reset()
# encr = xx.encrypt(text)
# print(encr)
# xx.reset()
# decr = xx.decrypt(encr)
# print(decr)