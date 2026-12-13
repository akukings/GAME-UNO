from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .kartu import WARNA, simbol
from .meja import Meja
from .models import Permainan

KUNCI = "permainan_id"   # session hanya menyimpan nomor baris Permainan

# mencari permainan milik browser ini di database (None jika belum ada)
def _cari_permainan(request):
    pk = request.session.get(KUNCI)
    if pk is None:
        return None
    return Permainan.objects.filter(pk=pk).first()

def index(request):
    permainan = _cari_permainan(request)
    if permainan is None:
        return render(request, "game/awal.html")

    g = permainan.ambil_meja()
    bisa_jalan = g.giliran_manusia and not g.menunggu_warna
    bawah = g.buangan[-2] if len(g.buangan) > 1 else None
    context = {
        "g": g,
        "tangan": [
            {"indeks": i, "kartu": k, "simbol": simbol(k),
             "boleh": bisa_jalan and g.boleh(k)}
            for i, k in enumerate(g.pemain[0]["tangan"])
        ],
        "lawan": [
            {"nama": p["nama"], "jumlah": len(p["tangan"]),
             "punggung": range(min(len(p["tangan"]), 10)),
             "aktif": not g.selesai and g.giliran == i}
            for i, p in enumerate(g.pemain) if not p["manusia"]
        ],
        "daftar_warna": WARNA,
        "atas": g.kartu_atas,
        "simbol_atas": simbol(g.kartu_atas),
        "bawah": bawah,
        "simbol_bawah": simbol(bawah) if bawah else "",
        "bisa_jalan": bisa_jalan,
        "giliran_cpu": not g.selesai and not g.giliran_manusia,
        "nama_giliran": g.pemain[g.giliran]["nama"],
    }
    return render(request, "game/meja.html", context)

# muat permainan dari database, jalankan satu aksi, simpan, lalu kembali ke meja
def _aksi(request, jalankan):
    permainan = _cari_permainan(request)
    if permainan is not None:
        g = permainan.ambil_meja()
        # "langkah" mencegah klik ganda atau tombol Back mengulang aksi lama
        if request.POST.get("langkah") == str(g.langkah):
            g.gerak = []
            jalankan(g)
            g.langkah += 1
            permainan.simpan_meja(g)
    return redirect("game:index")

@require_POST
def mulai(request):
    permainan = _cari_permainan(request) or Permainan()
    permainan.simpan_meja(Meja.baru())
    request.session[KUNCI] = permainan.pk
    return redirect("game:index")

@require_POST
def mainkan(request):
    try:
        indeks = int(request.POST.get("indeks", ""))
    except ValueError:
        return redirect("game:index")
    return _aksi(request, lambda g: g.mainkan(indeks))

@require_POST
def ambil(request):
    return _aksi(request, Meja.ambil)

@require_POST
def warna(request):
    return _aksi(request, lambda g: g.pilih_warna(request.POST.get("warna")))

@require_POST
def batal(request):
    return _aksi(request, Meja.batalkan)

@require_POST
def giliran_cpu(request):
    return _aksi(request, Meja.jalankan_cpu)
