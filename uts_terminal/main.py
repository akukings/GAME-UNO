# Jalankan: python main.py
# File pendukung: kartu.py, aturan.py, pemain.py, cpu.py (harus satu folder)
from kartu import buat_dek, acak_dek, nama_kartu, ambil_kartu
from aturan import jumlah_penalti
from pemain import buat_pemain, beri_kartu, tampil_tangan, pilih_kartu_manusia, pilih_warna_manusia
from cpu import pilih_kartu_cpu, warna_terbanyak

JUMLAH_PEMAIN = 3

# kartu pertama di meja harus kartu angka
def ambil_kartu_awal(dek):
    kartu = dek.pop()
    while kartu["jenis"] != "angka":
        dek.insert(0, kartu)        # kartu spesial dikembalikan ke dasar dek
        kartu = dek.pop()
    return kartu

# menampilkan keadaan meja
def tampil_status(daftar_pemain, kartu_atas, warna_aktif, giliran):
    print("")
    print("=============================================")
    print("Kartu teratas :", nama_kartu(kartu_atas))
    print("Warna aktif   :", warna_aktif)
    for p in daftar_pemain:
        print("  ", p["nama"], ":", len(p["tangan"]), "kartu")
    print("=============================================")
    print("Giliran", daftar_pemain[giliran]["nama"])

def main():
    print("=== GAME UNO (TERMINAL) ===")
    dek = buat_dek()
    acak_dek(dek)
    buangan = []
    daftar_pemain = [buat_pemain("Kamu", True),
                     buat_pemain("CPU1", False),
                     buat_pemain("CPU2", False)]

    for p in daftar_pemain:                 # bagikan 7 kartu ke tiap pemain
        p["tangan"].extend(ambil_kartu(dek, buangan, 7))

    kartu_atas = ambil_kartu_awal(dek)
    buangan.append(kartu_atas)
    warna_aktif = kartu_atas["warna"]

    giliran = 0
    selesai = False
    pemenang = ""
    pass_beruntun = 0                       # giliran berturut-turut tanpa ada kartu bergerak

    while not selesai:
        pemain = daftar_pemain[giliran]
        tampil_status(daftar_pemain, kartu_atas, warna_aktif, giliran)

        if pemain["manusia"]:
            tampil_tangan(pemain, kartu_atas, warna_aktif)
            indeks = pilih_kartu_manusia(pemain, kartu_atas, warna_aktif)
        else:
            indeks = pilih_kartu_cpu(pemain, kartu_atas, warna_aktif)

        if indeks == -1:                    # tidak melempar kartu, ambil 1 kartu
            diambil = beri_kartu(pemain, dek, buangan, 1)
            if diambil == 0:                # dek sudah habis total
                pass_beruntun = pass_beruntun + 1
            else:
                pass_beruntun = 0
            if pass_beruntun >= JUMLAH_PEMAIN:
                selesai = True
        else:
            pass_beruntun = 0
            kartu = pemain["tangan"].pop(indeks)
            buangan.append(kartu)
            kartu_atas = kartu
            print(pemain["nama"], "memainkan", nama_kartu(kartu))

            warna_aktif = kartu["warna"]
            if kartu["warna"] == "hitam":   # ganti warna dan +4 memilih warna baru
                if pemain["manusia"]:
                    warna_aktif = pilih_warna_manusia()
                else:
                    warna_aktif = warna_terbanyak(pemain["tangan"])
                print("Warna diganti menjadi", warna_aktif)

            if len(pemain["tangan"]) == 0:
                pemenang = pemain["nama"]
                selesai = True
            else:
                if len(pemain["tangan"]) == 1:
                    print("***", pemain["nama"], "berteriak UNO! ***")
                berikut = (giliran + 1) % JUMLAH_PEMAIN
                penalti = jumlah_penalti(kartu)   # 2 untuk +2, 4 untuk +4
                if penalti > 0:
                    korban = daftar_pemain[berikut]
                    beri_kartu(korban, dek, buangan, penalti)
                    print(">>", korban["nama"], "dilewati (tidak bisa jalan)")
                    giliran = berikut             # pemain berikutnya dilewati

        giliran = (giliran + 1) % JUMLAH_PEMAIN

    print("")
    print("=============================================")
    if pemenang == "":
        print("Permainan berakhir seri (kartu habis di dek).")
    elif pemenang == "Kamu":
        print("SELAMAT! Kamu memenangkan permainan!")
    else:
        print(pemenang, "menang. Coba lagi!")
    print("Terima kasih sudah bermain")

main()