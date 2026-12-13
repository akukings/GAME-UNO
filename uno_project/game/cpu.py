# Isi: "otak" CPU, yaitu cara CPU memilih kartu dan warna.
from random import randint
from .kartu import WARNA
from .aturan import bisa_dimainkan


# CPU memilih warna yang paling banyak dimiliki (pakai dictionary)
def warna_terbanyak(tangan):
    hitung = {"merah": 0, "biru": 0, "kuning": 0, "hijau": 0}
    for kartu in tangan:
        if kartu["warna"] != "hitam":
            hitung[kartu["warna"]] = hitung[kartu["warna"]] + 1
    terbaik = WARNA[randint(0, 3)]
    jumlah_terbaik = 0
    for warna, jumlah in hitung.items():
        if jumlah > jumlah_terbaik:
            terbaik = warna
            jumlah_terbaik = jumlah
    return terbaik


# CPU memilih kartu: utamakan kartu berwarna, kartu hitam disimpan dulu
# mengembalikan indeks kartu, atau -1 jika tidak ada kartu yang bisa dimainkan
def pilih_kartu_cpu(pemain, kartu_atas, warna_aktif):
    biasa = []
    hitam = []
    for i in range(len(pemain["tangan"])):
        kartu = pemain["tangan"][i]
        if bisa_dimainkan(kartu, kartu_atas, warna_aktif):
            if kartu["warna"] == "hitam":
                hitam.append(i)
            else:
                biasa.append(i)
    hasil = -1
    if len(biasa) > 0:
        hasil = biasa[randint(0, len(biasa) - 1)]
    elif len(hitam) > 0:
        hasil = hitam[0]
    return hasil