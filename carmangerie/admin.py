
from django.contrib import admin
from .models import (
    Ambalaj,
    Categorie,
    Conservare,
    Magazin,
    Raion,
    Produs,
)


@admin.register(Ambalaj)
class AmbalajAdmin(admin.ModelAdmin):
    list_display = ("id_ambalaj", "nume", "material", "pret", "capacitate", "reciclabil")
    search_fields = ("nume", "material")


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("id_categorie", "nume", "tip_carne", "culoare")
    search_fields = ("nume", "tip_carne")


@admin.register(Conservare)
class ConservareAdmin(admin.ModelAdmin):
    list_display = ("id_conservare", "metoda", "temperatura", "durata_zile")
    search_fields = ("metoda",)


@admin.register(Magazin)
class MagazinAdmin(admin.ModelAdmin):
    list_display = ("id_magazin", "denumire", "adresa", "telefon", "email")
    search_fields = ("denumire", "adresa", "email")


@admin.register(Raion)
class RaionAdmin(admin.ModelAdmin):
    list_display = ("id", "id_magazin", "nr_raion", "denumire", "suprafata")
    search_fields = ("denumire",)


@admin.register(Produs)
class ProdusAdmin(admin.ModelAdmin):
    list_display = ("id_produs", "nume", "pret", "gramaj", "categorie", "data_adaugare")
    search_fields = ("nume", "origine")
    list_filter = ("categorie",)
