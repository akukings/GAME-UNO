# Isi: data pemain dan semua hal yang berhubungan dengan pemain manusia.
from kartu import nama_kartu, ambil_kartu
from aturan import bisa_dimainkan

# pemain disimpan sebagai dictionary, tangan berupa list kartu
def buat_pemain(nama, manusia):
    return {"nama": nama, "tangan": [], "manusia": manusia}

# pemain mengambil kartu dari dek, mengembalikan jumlah kartu yang didapat
def beri_kartu(pemain, dek, buangan, jumlah):
    kartu_baru = ambil_kartu(dek, buangan, jumlah)
    pemain["tangan"].extend(kartu_baru)
    nama = pemain["nama"]
    banyak = len(kartu_baru)
    print(f"{nama} mengambil {banyak} kartu")
    if pemain["manusia"]:
        for kartu in kartu_baru:
            print("  Kamu mendapat:", nama_kartu(kartu))
    return banyak

# menampilkan kartu di tangan, tanda * berarti kartu bisa dimainkan
def tampil_tangan(pemain, kartu_atas, warna_aktif):
    print("Kartu di tanganmu:")
    for i in range(len(pemain["tangan"])):
        kartu = pemain["tangan"][i]
        tanda = " "
        if bisa_dimainkan(kartu, kartu_atas, warna_aktif):
            tanda = "*"
        nomor = i + 1
        nama = nama_kartu(kartu)
        print(f"  {nomor}. {tanda} {nama}")

# mengembalikan indeks kartu yang dipilih, atau -1 jika memilih mengambil kartu
def pilih_kartu_manusia(pemain, kartu_atas, warna_aktif):
    hasil = -1
    selesai = False
    while not selesai:
        try:
            pilihan = int(input("Pilih nomor kartu (0 = ambil kartu): "))
            if pilihan == 0:
                selesai = True
            elif pilihan < 1 or pilihan > len(pemain["tangan"]):
                print("Nomor kartu tidak ada!")
            elif not bisa_dimainkan(pemain["tangan"][pilihan - 1], kartu_atas, warna_aktif):
                print("Kartu itu belum bisa dimainkan!")
            else:
                hasil = pilihan - 1
                selesai = True
        except ValueError:
            print("Masukkan angka saja!")
    return hasil

# meminta pemain memilih warna baru
def pilih_warna_manusia():
    print("Pilih warna: 1.merah  2.biru  3.kuning  4.hijau")
    warna = ""
    while warna == "":
        pilihan = input("Masukkan pilihan (1-4): ")
        match pilihan:
            case "1":
                warna = "merah"
            case "2":
                warna = "biru"
            case "3":
                warna = "kuning"
            case "4":
                warna = "hijau"
            case _:
                print("Pilihan tidak ada!")
    return warna