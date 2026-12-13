import json

from django.db import models
from .meja import Meja

# satu baris tabel = satu permainan; keadaan meja disimpan sebagai teks JSON
class Permainan(models.Model):
    data = models.TextField()
    dibuat = models.DateTimeField(auto_now_add=True)
    diubah = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Permainan {self.id}"

    # JSON di database -> objek Meja
    def ambil_meja(self):
        return Meja.dari_dict(json.loads(self.data))

    # objek Meja -> JSON di database
    def simpan_meja(self, meja):
        self.data = json.dumps(meja.ke_dict())
        self.save()
