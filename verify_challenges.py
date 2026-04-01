"""Script to verify and generate correct challenge data."""
import base64

# ── crypto_001 Caesar (shift 6) ──────────────────────────────────────────────
plaintext = "SECRETS HIDDEN IN THE CODE"
shift = 6
encrypted = ''.join(
    chr((ord(c) - ord('A') + shift) % 26 + ord('A')) if c.isupper() else c
    for c in plaintext
)
decrypted = ''.join(
    chr((ord(c) - ord('A') - shift) % 26 + ord('A')) if c.isupper() else c
    for c in encrypted
)
print(f"crypto_001 encrypted (shift {shift}): {encrypted}")
print(f"crypto_001 decrypted: {decrypted}")

# ── crypto_002 ROT13 ─────────────────────────────────────────────────────────
encoded = "synt{ebg_guvegrra_vf_sha}"
decoded = ''.join(
    chr((ord(c) - ord('a') + 13) % 26 + ord('a')) if c.islower() else
    chr((ord(c) - ord('A') + 13) % 26 + ord('A')) if c.isupper() else c
    for c in encoded
)
print(f"crypto_002 ROT13: {decoded}")

# ── crypto_003 Base64 ────────────────────────────────────────────────────────
b64 = "ZmxhZ3tiYXNlX3NpeHR5X2ZvdXJfaXNfbm90X2VuY3J5cHRpb259"
print(f"crypto_003 Base64: {base64.b64decode(b64).decode()}")

# ── crypto_004 Hex ───────────────────────────────────────────────────────────
hex_data = "666c61677b6865785f746f5f61736369695f69735f656173797d"
print(f"crypto_004 Hex: {bytes.fromhex(hex_data).decode()}")

# ── crypto_005 Binary ────────────────────────────────────────────────────────
binary = "01100110 01101100 01100001 01100111 01111011 01100010 01101001 01101110 01100001 01110010 01111001 01011111 01101001 01110011 01011111 01100010 01100001 01110011 01101001 01100011 01111101"
print(f"crypto_005 Binary: {''.join(chr(int(b,2)) for b in binary.split())}")

# ── crypto_006 Morse ─────────────────────────────────────────────────────────
MORSE = {
    'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....',
    'I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.',
    'Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-',
    'Y':'-.--','Z':'--..',
}
message = "MORSE CODE IS OLD"
morse_enc = ' / '.join(' '.join(MORSE[c] for c in word) for word in message.split())
print(f"crypto_006 Morse encoded: {morse_enc}")

# ── crypto_007 Atbash ────────────────────────────────────────────────────────
plaintext_a = "FLAG{ATBASH_CIPHER_EASY}"
enc_a = ''.join(chr(ord('Z') - (ord(c) - ord('A'))) if c.isupper() else c for c in plaintext_a)
dec_a = ''.join(chr(ord('Z') - (ord(c) - ord('A'))) if c.isupper() else c for c in enc_a)
print(f"crypto_007 Atbash encrypted: {enc_a}")
print(f"crypto_007 Atbash decrypted: {dec_a}")

# ── crypto_008 Base32 ────────────────────────────────────────────────────────
flag_008 = "flag{base32_is_similar}"
b32 = base64.b32encode(flag_008.encode()).decode()
print(f"crypto_008 Base32 encoded: {b32}")
print(f"crypto_008 Base32 decoded: {base64.b32decode(b32).decode()}")

# ── crypto_009 XOR 0x42 ──────────────────────────────────────────────────────
flag_009 = "flag{xor_is_easy_mode}"
xb = bytes([b ^ 0x42 for b in flag_009.encode()])
print(f"crypto_009 XOR 0x42 hex: {xb.hex()}")
print(f"crypto_009 XOR 0x42 spaced: {' '.join(xb.hex()[i:i+2] for i in range(0,len(xb.hex()),2))}")
print(f"crypto_009 XOR decoded: {bytes([b^0x42 for b in xb]).decode()}")

# ── crypto_010 Vigenere HACK ─────────────────────────────────────────────────
flag_010 = "flag{vigenere_cracked_again}"
key_010 = "HACK"
enc_10 = []
ki = 0
for c in flag_010:
    if c.isalpha():
        s = ord(key_010[ki % 4]) - ord('A')
        enc_10.append(chr((ord(c.upper()) - ord('A') + s) % 26 + ord('A')))
        ki += 1
    else:
        enc_10.append(c)
cipher_10 = ''.join(enc_10)
print(f"crypto_010 Vigenere encrypted: {cipher_10}")
dec_10 = []
ki = 0
for c in cipher_10:
    if c.isalpha():
        s = ord(key_010[ki % 4]) - ord('A')
        dec_10.append(chr((ord(c) - ord('A') - s) % 26 + ord('a')))
        ki += 1
    else:
        dec_10.append(c)
print(f"crypto_010 Vigenere decrypted: {''.join(dec_10)}")

# ── crypto_011 Rail Fence 3 rails ───────────────────────────────────────────
flag_011 = "flag{rail_fence_is_a_cipher}"
n_rails = 3
rails = [''] * n_rails
rail, direction = 0, 1
for c in flag_011:
    rails[rail] += c
    if rail == 0:
        direction = 1
    elif rail == n_rails - 1:
        direction = -1
    rail += direction
cipher_11 = ''.join(rails)
print(f"crypto_011 Rail Fence: {cipher_11}")
# Decode verification
marks = []
rail, direction = 0, 1
for i in range(len(flag_011)):
    marks.append(rail)
    if rail == 0: direction = 1
    elif rail == n_rails - 1: direction = -1
    rail += direction
sorted_idx = sorted(range(len(flag_011)), key=lambda i: marks[i])
dec_11 = [''] * len(flag_011)
for j, idx in enumerate(sorted_idx):
    dec_11[idx] = cipher_11[j]
print(f"crypto_011 Rail Fence decoded: {''.join(dec_11)}")

# ── crypto_013 ROT47 ─────────────────────────────────────────────────────────
flag_013 = "flag{rot47_cipher_decode}"
cipher_13 = ''.join(chr(33 + (ord(c) - 33 + 47) % 94) if 33 <= ord(c) <= 126 else c for c in flag_013)
verify_13 = ''.join(chr(33 + (ord(c) - 33 + 47) % 94) if 33 <= ord(c) <= 126 else c for c in cipher_13)
print(f"crypto_013 ROT47 ciphertext: {cipher_13}")
print(f"crypto_013 ROT47 decoded: {verify_13}")

# ── crypto_017 Substitution (keyboard layout) ────────────────────────────────
plain_alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
cipher_alpha = 'QWERTYUIOPASDFGHJKLZXCVBNM'
p2c = dict(zip(plain_alpha, cipher_alpha))
c2p = dict(zip(cipher_alpha, plain_alpha))
flag_017 = "FLAG{SUBSTITUTION_NOT_HARD}"
enc_17 = ''.join(p2c.get(c, c) for c in flag_017)
dec_17 = ''.join(c2p.get(c, c) for c in enc_17)
print(f"crypto_017 Substitution encrypted: {enc_17}")
print(f"crypto_017 Substitution decrypted: {dec_17}")

# ── crypto_018 Base58 ────────────────────────────────────────────────────────
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58enc(data):
    n = int.from_bytes(data.encode() if isinstance(data, str) else data, 'big')
    r = []
    while n:
        n, rem = divmod(n, 58)
        r.append(B58[rem])
    return ''.join(reversed(r))
def b58dec(s):
    n = 0
    for c in s:
        n = n * 58 + B58.index(c)
    length = (n.bit_length() + 7) // 8
    return n.to_bytes(length, 'big').decode()
flag_018 = "flag{base58_is_for_bitcoin}"
enc_18 = b58enc(flag_018)
print(f"crypto_018 Base58 encoded: {enc_18}")
print(f"crypto_018 Base58 decoded: {b58dec(enc_18)}")

# ── crypto_019 XOR KEY! ──────────────────────────────────────────────────────
flag_019 = "flag{xor_multi_byte_rocks}"
key_019 = b"KEY!"
xb19 = bytes([b ^ key_019[i % 4] for i, b in enumerate(flag_019.encode())])
print(f"crypto_019 XOR KEY! hex: {xb19.hex()}")
print(f"crypto_019 XOR KEY! spaced: {' '.join(xb19.hex()[i:i+2] for i in range(0,len(xb19.hex()),2))}")
print(f"crypto_019 XOR decoded: {bytes([b^key_019[i%4] for i,b in enumerate(xb19)]).decode()}")

# ── crypto_020 Caesar brute force (shift 21) ─────────────────────────────────
plaintext_20 = "Hello, there is the secret!"
shift_20 = 21
enc_20 = ''.join(
    chr((ord(c)-ord('A')+shift_20)%26+ord('A')) if c.isupper() else
    chr((ord(c)-ord('a')+shift_20)%26+ord('a')) if c.islower() else c
    for c in plaintext_20
)
dec_20 = ''.join(
    chr((ord(c)-ord('A')-shift_20)%26+ord('A')) if c.isupper() else
    chr((ord(c)-ord('a')-shift_20)%26+ord('a')) if c.islower() else c
    for c in enc_20
)
print(f"crypto_020 Caesar enc (shift {shift_20}): {enc_20}")
print(f"crypto_020 Caesar dec: {dec_20}")

# ── crypto_021 Columnar Transposition ───────────────────────────────────────
flag_021 = "flag{transposition_cipher}"
key_021 = "ZEBRA"
col_order = sorted(range(len(key_021)), key=lambda i: key_021[i])
n_cols = len(key_021)
padded = flag_021.ljust(((len(flag_021)+n_cols-1)//n_cols)*n_cols, 'X')
n_rows = len(padded) // n_cols
grid = [padded[i*n_cols:(i+1)*n_cols] for i in range(n_rows)]
cipher_21 = ''.join(row[col] for col in col_order for row in grid)
print(f"crypto_021 Columnar ciphertext: {cipher_21} (len={len(cipher_21)})")
print(f"crypto_021 Grid: {grid}")

# ── crypto_022 RSA Common Modulus ───────────────────────────────────────────
def extended_gcd(a, b):
    if a == 0: return b, 0, 1
    g, x, y = extended_gcd(b % a, a)
    return g, y - (b // a) * x, x

def modinv(a, m):
    g, x, _ = extended_gcd(a % m, m)
    return x % m

n = 77; e1 = 7; e2 = 11; m_val = 10
c1 = pow(m_val, e1, n); c2 = pow(m_val, e2, n)
print(f"crypto_022 RSA: n={n}, e1={e1}, c1={c1}, e2={e2}, c2={c2}")
a, b = -3, 2
print(f"  a*e1+b*e2 = {a}*{e1}+{b}*{e2} = {a*e1+b*e2}")
recovered = (modinv(pow(c1, -a, n), n) * pow(c2, b, n)) % n
print(f"  Recovered m = {recovered}")

# ── crypto_023 Playfair ──────────────────────────────────────────────────────
def make_playfair_grid(key):
    key = key.upper().replace('J', 'I')
    seen = set(); gc = []
    for c in key:
        if c not in seen and c.isalpha(): seen.add(c); gc.append(c)
    for c in 'ABCDEFGHIKLMNOPQRSTUVWXYZ':
        if c not in seen: seen.add(c); gc.append(c)
    return [gc[i*5:(i+1)*5] for i in range(5)]

def playfair_decrypt(ct, key):
    grid = make_playfair_grid(key)
    pos = {ch: (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row)}
    result = ''
    for i in range(0, len(ct), 2):
        a, b = ct[i], ct[i+1]
        ra, ca = pos[a]; rb, cb = pos[b]
        if ra == rb: result += grid[ra][(ca-1)%5] + grid[rb][(cb-1)%5]
        elif ca == cb: result += grid[(ra-1)%5][ca] + grid[(rb-1)%5][cb]
        else: result += grid[ra][cb] + grid[rb][ca]
    return result

def playfair_encrypt(pt, key):
    grid = make_playfair_grid(key)
    pos = {ch: (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row)}
    pt = pt.upper().replace('J','I')
    prep = ''
    i = 0
    while i < len(pt):
        prep += pt[i]
        if i+1 < len(pt) and pt[i] == pt[i+1]: prep += 'X'
        i += 1
    if len(prep) % 2: prep += 'X'
    result = ''
    for i in range(0, len(prep), 2):
        a, b = prep[i], prep[i+1]
        ra, ca = pos[a]; rb, cb = pos[b]
        if ra == rb: result += grid[ra][(ca+1)%5] + grid[rb][(cb+1)%5]
        elif ca == cb: result += grid[(ra+1)%5][ca] + grid[(rb+1)%5][cb]
        else: result += grid[ra][cb] + grid[rb][ca]
    return result

plain_23 = "PLAYFAIRWORKS"
cipher_23 = playfair_encrypt(plain_23, "MONARCHY")
dec_23 = playfair_decrypt(cipher_23, "MONARCHY")
print(f"crypto_023 Playfair encrypt '{plain_23}': {cipher_23}")
print(f"crypto_023 Playfair decrypt: {dec_23}")

# ── crypto_024 OTP Reuse ─────────────────────────────────────────────────────
c1h = "1c0111001f010100061a024b53535009181c"
c2h = "686974207468652062756c6c277320657965"
c1b = bytes.fromhex(c1h); c2b = bytes.fromhex(c2h)
m2 = b"hit the bull's eye"
key24 = bytes([a ^ b for a, b in zip(c2b, m2)])
m1 = bytes([a ^ b for a, b in zip(c1b, key24)])
print(f"crypto_024 OTP m1: {m1}")
print(f"crypto_024 OTP key: {key24.hex()}")

# ── crypto_025 Beaufort ──────────────────────────────────────────────────────
flag_025 = "BEAUFORT_NOT_TOO_BAD"
key_025 = "BEAUFORT"
enc_25 = ''
ki = 0
for c in flag_025:
    if c.isalpha():
        k = ord(key_025[ki % len(key_025)]) - ord('A')
        p = ord(c) - ord('A')
        enc_25 += chr((k - p) % 26 + ord('A'))
        ki += 1
    else:
        enc_25 += c
dec_25 = ''
ki = 0
for c in enc_25:
    if c.isalpha():
        k = ord(key_025[ki % len(key_025)]) - ord('A')
        ci = ord(c) - ord('A')
        dec_25 += chr((k - ci) % 26 + ord('A'))
        ki += 1
    else:
        dec_25 += c
print(f"crypto_025 Beaufort encrypted: {enc_25}")
print(f"crypto_025 Beaufort decrypted: {dec_25}")

# ── steg checks ──────────────────────────────────────────────────────────────
vals_steg008 = "01000110 01101100 01100001 01100111 01111011 01110001 01110010 01011111 01100011 01101111 01100100 01100101 01011111 01110011 01110100 01100101 01100111 01111101"
steg_008_dec = ''.join(chr(int(b,2)) for b in vals_steg008.split())
print(f"steg_008 binary: {steg_008_dec}")  # 01000110=70=F (uppercase!), flag has lowercase

# Generate correct binary for "flag{qr_code_steg}"
flag_steg008 = "flag{qr_code_steg}"
binary_correct = ' '.join(format(ord(c), '08b') for c in flag_steg008)
print(f"steg_008 correct binary: {binary_correct}")

# fore_004
pcap = "666c61677b6e6574776f726b5f666f72656e73696373 7d".replace(' ','')
print(f"fore_004 PCAP: {bytes.fromhex(pcap).decode()}")

# fore_008
combined = "666c61677b" + "666f72656e" + "6e736963735f6368616c" + "6c656e67657d"
print(f"fore_008 Fragments: {bytes.fromhex(combined).decode()}")

# rev_006 tiny VM
r0 = 102 + 36
r2 = 97 + 7
r0b = 103 ^ 4
print(f"rev_006 VM outputs: chr({r0})={chr(r0)}, chr({r2})={chr(r2)}, chr({r0b})={chr(r0b)}")

# steg_013 color palette - fix missing }
vals_13 = [102,108,97,103,123,115,116,101,103,95,108,100,125]
result_13 = ''.join(chr(v) for v in vals_13)
print(f"steg_013 with close brace: {result_13}")

print("DONE")
