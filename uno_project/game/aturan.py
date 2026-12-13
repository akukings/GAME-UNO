# Isi: aturan permainan UNO (kartu mana yang boleh dilempar dan efek kartu).


# kartu boleh dilempar jika warnanya sama, angka/jenisnya sama, atau kartu hitam
def bisa_dimainkan(kartu, kartu_atas, warna_aktif):
    hasil = False
    if kartu["warna"] == "hitam":
        hasil = True
    elif kartu["warna"] == warna_aktif:
        hasil = True
    elif kartu["jenis"] == kartu_atas["jenis"]:
        if kartu["jenis"] == "angka":
            if kartu["nilai"] == kartu_atas["nilai"]:
                hasil = True
        else:
            hasil = True        # sama-sama kartu +2
    return hasil


# berapa kartu yang harus diambil pemain berikutnya (dan ia dilewati)
def jumlah_penalti(kartu):
    hasil = 0
    match kartu["jenis"]:
        case "+2":
            hasil = 2
        case "+4":
            hasil = 4
    return hasil