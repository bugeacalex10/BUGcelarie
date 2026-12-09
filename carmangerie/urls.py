from django.urls import path,re_path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("index", views.index, name="index"),
    path("reduceri", views.reduceri, name="reduceri"),
    path("locatii", views.locatii, name="locatii"),
    path("info", views.info, name="info"),
    
    path("log", views.log, name="log"),
    path("istoric", views.istoric, name="istoric"),
    path("despre", views.despre, name="despre"),

    path("produse", views.produse, name="produse"),
    path("produse/categorie/<int:id>", views.produse_categorie, name="produse_categorie"),
    path("contact", views.contact, name="contact"),
    path("cos_virtual", views.cos_virtual, name="cos_virtual"),
    path("in_lucru", views.in_lucru, name="in_lucru"),

    path("pdf/", views.genereaza_pdf, name = "genereaza_pdf"),
    
    re_path(
        r"^accesare(?P<id>[0-9]+)/?$",
        views.detalii_accesare,
        name="detalii_accesare"
    ),
]

