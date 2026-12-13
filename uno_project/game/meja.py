from .aturan import bisa_dimainkan, jumlah_penalti
from .cpu import pilih_kartu_cpu, warna_terbanyak
from .kartu import WARNA, acak_dek, ambil_kartu, buat_dek, nama_kartu

JUMLAH_PEMAIN = 3
BANYAK_CATATAN = 8

# pemain disimpan sebagai dictionary, tangan berupa list kartu
def buat_pemain(nama, manusia):
    return {"nama": nama, "tangan": [], "manusia": manusia}

class Meja:
    # semua atribut berupa dict/list/angka/teks, jadi bisa disimpan sebagai JSON di database
    ATRIBUT = (
        "dek", "buangan", "pemain", "warna_aktif", "giliran", "selesai",
        "pemenang", "pass_beruntun", "menunggu_warna", "catatan", "langkah", "gerak", "batal",
    )

    @classmethod
    def baru(cls):
        g = cls()
        g.dek = buat_dek()
        acak_dek(g.dek)
        g.buangan = []
        g.pemain = [buat_pemain("Kamu", True),
                    buat_pemain("CPU1", False),
                    buat_pemain("CPU2", False)]
        for p in g.pemain:
            p["tangan"].extend(ambil_kartu(g.dek, g.buangan, 7))

        # kartu pertama di meja harus kartu angka
        awal = g.dek.pop()
        while awal["jenis"] != "angka":
            g.dek.insert(0, awal)
            awal = g.dek.pop()
        g.buangan.append(awal)

        g.warna_aktif = awal["warna"]
        g.giliran = 0
        g.selesai = False
        g.pemenang = ""
        g.pass_beruntun = 0
        g.menunggu_warna = False
        g.catatan = []
        g.langkah = 0
        g.gerak = []          # untuk animasi
        g.batal = None        # untuk tombol Batal saat memilih warna
        g.catat(f"Permainan dimulai dengan {nama_kartu(awal)}.")
        return g

    @classmethod
    def dari_dict(cls, data):
        g = cls()
        for nama in cls.ATRIBUT:
            setattr(g, nama, data[nama])
        return g

    def ke_dict(self):
        return {nama: getattr(self, nama) for nama in self.ATRIBUT}

    # ---------- informasi ----------
    @property
    def kartu_atas(self):
        return self.buangan[-1]

    @property
    def giliran_manusia(self):
        return not self.selesai and self.pemain[self.giliran]["manusia"]

    def boleh(self, kartu):
        return bisa_dimainkan(kartu, self.kartu_atas, self.warna_aktif)

    def catat(self, teks):
        self.catatan = ([teks] + self.catatan)[:BANYAK_CATATAN]

    # ---------- aksi ----------
    def mainkan(self, indeks):
        """Pemain manusia melempar kartu. Aksi yang tidak sah diabaikan."""
        if not self.giliran_manusia or self.menunggu_warna:
            return
        tangan = self.pemain[self.giliran]["tangan"]
        if 0 <= indeks < len(tangan) and self.boleh(tangan[indeks]):
            self._lempar(indeks)

    def pilih_warna(self, warna):
        if self.menunggu_warna and warna in WARNA:
            self.menunggu_warna = False
            self.warna_aktif = warna
            self.catat(f"Warna diganti menjadi {warna}.")
            self._setelah_lempar()

    def batalkan(self):
        """Tarik lagi kartu hitam selama warna belum dipilih."""
        if self.menunggu_warna:
            kartu = self.buangan.pop()
            self.pemain[self.giliran]["tangan"].insert(self.batal["indeks"], kartu)
            self.warna_aktif = self.batal["warna"]
            self.menunggu_warna = False
            self.catat("Kartu ditarik kembali.")

    def ambil(self):
        if self.giliran_manusia and not self.menunggu_warna:
            self._ambil_satu()

    def jalankan_cpu(self):
        if self.selesai or self.pemain[self.giliran]["manusia"]:
            return
        indeks = pilih_kartu_cpu(
            self.pemain[self.giliran], self.kartu_atas, self.warna_aktif)
        if indeks == -1:
            self._ambil_satu()
        else:
            self._lempar(indeks)

    # ---------- bagian dalam ----------
    def _ambil_satu(self):
        pemain = self.pemain[self.giliran]
        baru = ambil_kartu(self.dek, self.buangan, 1)
        pemain["tangan"].extend(baru)
        self.gerak.append({"tipe": "ambil", "pemain": self.giliran, "n": len(baru)})
        if pemain["manusia"] and baru:
            self.catat(f"Kamu mengambil {nama_kartu(baru[0])}.")
        else:
            self.catat(f"{pemain['nama']} mengambil {len(baru)} kartu.")

        self.pass_beruntun = 0 if baru else self.pass_beruntun + 1
        if self.pass_beruntun >= JUMLAH_PEMAIN:
            self.selesai = True
        self._lanjut()

    def _lempar(self, indeks):
        pemain = self.pemain[self.giliran]
        self.pass_beruntun = 0
        self.batal = {"indeks": indeks, "warna": self.warna_aktif}
        self.gerak.append({"tipe": "lempar", "pemain": self.giliran})
        kartu = pemain["tangan"].pop(indeks)
        self.buangan.append(kartu)
        self.catat(f"{pemain['nama']} memainkan {nama_kartu(kartu)}.")
        self.warna_aktif = kartu["warna"]

        if kartu["warna"] == "hitam":
            if not pemain["manusia"]:
                self.warna_aktif = warna_terbanyak(pemain["tangan"])
                self.catat(f"Warna diganti menjadi {self.warna_aktif}.")
            elif pemain["tangan"]:
                self.menunggu_warna = True    # tunggu pemain memilih warna
                return
        self._setelah_lempar()

    def _setelah_lempar(self):
        pemain = self.pemain[self.giliran]
        if not pemain["tangan"]:
            self.selesai = True
            self.pemenang = pemain["nama"]
        else:
            if len(pemain["tangan"]) == 1:
                self.catat(f"{pemain['nama']} berteriak UNO!")
            penalti = jumlah_penalti(self.kartu_atas)
            if penalti:
                berikut = (self.giliran + 1) % JUMLAH_PEMAIN
                korban = self.pemain[berikut]
                baru = ambil_kartu(self.dek, self.buangan, penalti)
                korban["tangan"].extend(baru)
                self.gerak.append({"tipe": "ambil", "pemain": berikut, "n": len(baru)})
                self.catat(f"{korban['nama']} mengambil {len(baru)} kartu dan dilewati.")
                self.giliran = berikut
        self._lanjut()

    def _lanjut(self):
        if not self.selesai:
            self.giliran = (self.giliran + 1) % JUMLAH_PEMAIN
