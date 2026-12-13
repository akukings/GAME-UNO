import json
import random

from django.test import TestCase
from django.urls import reverse

from .meja import Meja
from .models import Permainan


def total_kartu(g):
    return len(g.dek) + len(g.buangan) + sum(len(p["tangan"]) for p in g.pemain)


class MejaTest(TestCase):
    def test_banyak_permainan_selalu_selesai_dan_tetap_46_kartu(self):
        random.seed(1)
        for _ in range(300):
            g = Meja.baru()
            for _ in range(2000):
                if g.selesai:
                    break
                if g.menunggu_warna:
                    g.pilih_warna("merah")
                elif g.giliran_manusia:
                    boleh = [i for i, k in enumerate(g.pemain[0]["tangan"]) if g.boleh(k)]
                    g.mainkan(boleh[0]) if boleh else g.ambil()
                else:
                    g.jalankan_cpu()
                self.assertEqual(total_kartu(g), 46)
            self.assertTrue(g.selesai)

    def test_batal_mengembalikan_kartu(self):
        g = Meja.baru()
        g.pemain[0]["tangan"][2] = {"warna": "hitam", "jenis": "ganti", "nilai": 0}
        sebelum = (list(g.pemain[0]["tangan"]), g.warna_aktif, g.kartu_atas)
        g.mainkan(2)
        self.assertTrue(g.menunggu_warna)
        g.batalkan()
        self.assertEqual((g.pemain[0]["tangan"], g.warna_aktif, g.kartu_atas), sebelum)
        self.assertTrue(g.giliran_manusia)


class HalamanTest(TestCase):
    def test_alur_halaman_dan_database(self):
        self.assertContains(self.client.get("/"), "Mulai bermain")
        self.client.post(reverse("game:mulai"))
        self.assertContains(self.client.get("/"), "Giliranmu")
        self.assertEqual(Permainan.objects.count(), 1)

        pk = self.client.session["permainan_id"]
        self.client.post(reverse("game:ambil"), {"langkah": 0})
        data = json.loads(Permainan.objects.get(pk=pk).data)
        self.assertEqual(len(data["pemain"][0]["tangan"]), 8)

        # kirim ulang aksi lama harus diabaikan
        self.client.post(reverse("game:ambil"), {"langkah": 0})
        data = json.loads(Permainan.objects.get(pk=pk).data)
        self.assertEqual(data["langkah"], 1)

    def test_game_baru_memakai_baris_yang_sama(self):
        self.client.post(reverse("game:mulai"))
        self.client.post(reverse("game:mulai"))
        self.assertEqual(Permainan.objects.count(), 1)
