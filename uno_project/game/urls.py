from django.urls import path

from . import views

app_name = "game"

urlpatterns = [
    path("", views.index, name="index"),
    path("mulai/", views.mulai, name="mulai"),
    path("main/", views.mainkan, name="mainkan"),
    path("ambil/", views.ambil, name="ambil"),
    path("warna/", views.warna, name="warna"),
    path("batal/", views.batal, name="batal"),
    path("cpu/", views.giliran_cpu, name="cpu"),
]
