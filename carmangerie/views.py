from django.shortcuts import render, get_object_or_404
from django.contrib import messages

# Create your views here.
from django.http import HttpResponse
from datetime import datetime
from .models import Ambalaj
from .models import Magazin
from .models import Categorie, Produs, Conservare, Raion
from django.core.mail import send_mail
from .forms import FiltrareProduseForm

from django.template.loader import render_to_string
from weasyprint import HTML

accesari = []
class Accesare:
    nr_accesari = 0

    def __init__(self,request):
        Accesare.nr_accesari += 1
        self.id = Accesare.nr_accesari
        self.ip_client = getattr(request, "ip", None)
        self._url = request.get_full_path()
        self.parametri = dict(request.GET)
        self._data = datetime.now()
        accesari.append(self)
        print(self)

    def __str__(self):
        return (
            f"id: {self.id}, "
            f"ip: {self.ip_client}, "
            f"url: {self.url()}, "
            f"pagina: {self.pagina()}, "
            f"data: {self.data()}, "
            f"parametri: {self.lista_parametri()}"
        )

    def lista_parametri(self):
        return list(self.parametri.items())

    def url(self):
        return self._url

    def pagina(self):
        return self._url.split("?")[0]

    def data(self, format="%A, %d %B %Y"):
        zile = [
            "Luni","Marti","Miercuri","Joi","Vineri","Sambata","Duminica"
        ]
        luni = [
            "Ianuarie","Februarie","Martie","Aprilie","Mai","Iunie","Iulie","August",
            "Septembrie","Octombrie","Noiembrie","Decembrie"
        ]
        rezultat = self._data.strftime(format)
        rezultat = rezultat.replace(
            self._data.strftime("%A"),
            zile[self._data.weekday()]
        )
        rezultat = rezultat.replace(
            self._data.strftime("%B"),
            luni[self._data.month - 1]
        )
        return rezultat

    
def index(request):
    accesare = Accesare(request)
    messages.success(request, "Bine ai venit la BUGcelarie!")
    messages.debug(request, "Pagina index a fost accesata.")
    trimite_email()
    return render(request, "index.html")

def reduceri(request):
    messages.info(request, "Consulta ofertele disponibile.")
    messages.warning(request, "Reducerile pot avea disponibilitate limitata.")
    return render(request, "reduceri.html")

def locatii(request):
    magazine = Magazin.objects.all()
    messages.success(request, "Lista magazinelor a fost incarcata.")
    messages.debug(request, f"Au fost gasite {magazine.count()} magazine.")
    return render(request, "locatii.html", {
        "magazine": magazine
    })

def info(request):
    accesare = Accesare(request)
    messages.info(request, "Pagina de informatii a fost accesata.")
    messages.warning(request, "Informatiile afisate sunt generate la momentul accesarii.")
    tip = request.GET.get("data","")
    if tip == 'zi':
        continut = f"<p>DATA: {accesare.data()}</p>"
    elif tip == "timp":
        continut = f"<p>Ora: {accesare._data.strftime('%H:%M:%S')}</p>"
    else:
        continut = f"<p>Data și ora: {accesare.data()}, {accesare._data.strftime('%H:%M:%S')}</p>"
    return render(request,"info.html",{
        "continut":continut
    })


def produse(request):
    categorii = Categorie.objects.all()
    form = FiltrareProduseForm(request.GET or None)
    produse = Produs.objects.all()

    sortare = request.GET.get("sort")

    if sortare == "pret_asc":
        produse = produse.order_by("pret")
    elif sortare == "pret_desc":
        produse = produse.order_by("-pret")
    elif sortare == "nume":
        produse = produse.order_by("nume")

    if form.is_valid():
        nume = form.cleaned_data.get("nume")
        pret_min = form.cleaned_data.get("pret_min")
        pret_max = form.cleaned_data.get("pret_max")
        gramaj_min = form.cleaned_data.get("gramaj_min")
        gramaj_max = form.cleaned_data.get("gramaj_max")
        origine = form.cleaned_data.get("origine")
        descriere = form.cleaned_data.get("descriere")
        conditii_pastrare = form.cleaned_data.get("conditii_pastrare")
        categorie = form.cleaned_data.get("categorie")
        magazine = form.cleaned_data.get("magazine")
        ambalaje = form.cleaned_data.get("ambalaje")
        metode_conservare = form.cleaned_data.get("metode_conservare")

        if nume:
            produse = produse.filter(nume__icontains=nume)

        if pret_min is not None:
            produse = produse.filter(pret__gte=pret_min)

        if pret_max is not None:
            produse = produse.filter(pret__lte=pret_max)

        if gramaj_min is not None:
            produse = produse.filter(gramaj__gte=gramaj_min)

        if gramaj_max is not None:
            produse = produse.filter(gramaj__lte=gramaj_max)

        if origine:
            produse = produse.filter(origine__icontains=origine)

        if descriere:
            produse = produse.filter(descriere__icontains=descriere)

        if conditii_pastrare:
            produse = produse.filter(
                conditii_pastrare__icontains=conditii_pastrare
            )

        if categorie:
            produse = produse.filter(categorie=categorie)

        if magazine:
            produse = produse.filter(magazine__in=magazine)

        if ambalaje:
            produse = produse.filter(ambalaje__in=ambalaje)

        if metode_conservare:
            produse = produse.filter(
                metode_conservare__in=metode_conservare
            )

        produse = produse.distinct()

    paginator = Paginator(
        produse,
        form.cleaned_data.get("produse_pe_pagina", 12)
        if form.is_valid()
        else 12
    )

    pagina = request.GET.get("page")
    produse_pagina = paginator.get_page(pagina)

    query_params = request.GET.copy()
    query_params.pop("page", None)
    query_string = query_params.urlencode()

    messages.success(request, "Categoriile au fost incarcate.")

    if not produse_pagina:
        messages.warning(
            request,
            "Nu au fost gasite produse pentru filtrele selectate."
        )

    return render(request, "produse.html", {
        "categorii": categorii,
        "form": form,
        "produse": produse_pagina,
        "coloane": form.cleaned_data.get("coloane", 3)
        if form.is_valid()
        else 3,
        "query_string": query_string,
    })

def produse_categorie(request, id):
    categorie = get_object_or_404(
        Categorie,
        id_categorie=id
    )

    form = FiltrareProduseForm(
        request.GET or None,
        categorie_fixa=categorie
    )

    if "categorie" in request.GET:
        categorie_id = request.GET.get("categorie")

        try:
            categorie_id = int(categorie_id)

            if categorie_id != categorie.id_categorie:
                messages.error(
                    request,
                    "Nu poti modifica categoria pe pagina acesteia."
                )

        except (ValueError, TypeError):
            messages.error(
                request,
                "Valoarea categoriei este invalida."
            )

    produse = Produs.objects.filter(
        categorie=categorie
    ).select_related(
        "categorie"
    ).prefetch_related(
        "ambalaje",
        "metode_conservare",
        "magazine"
    )

    sortare = request.GET.get("sort")

    if sortare == "pret_asc":
        produse = produse.order_by("pret")
    elif sortare == "pret_desc":
        produse = produse.order_by("-pret")
    elif sortare == "nume":
        produse = produse.order_by("nume")

    if form.is_valid():
        nume = form.cleaned_data.get("nume")
        pret_min = form.cleaned_data.get("pret_min")
        pret_max = form.cleaned_data.get("pret_max")
        gramaj_min = form.cleaned_data.get("gramaj_min")
        gramaj_max = form.cleaned_data.get("gramaj_max")
        origine = form.cleaned_data.get("origine")
        descriere = form.cleaned_data.get("descriere")
        conditii_pastrare = form.cleaned_data.get("conditii_pastrare")
        magazine = form.cleaned_data.get("magazine")
        ambalaje = form.cleaned_data.get("ambalaje")
        metode_conservare = form.cleaned_data.get("metode_conservare")

        if nume:
            produse = produse.filter(nume__icontains=nume)

        if pret_min is not None:
            produse = produse.filter(pret__gte=pret_min)

        if pret_max is not None:
            produse = produse.filter(pret__lte=pret_max)

        if gramaj_min is not None:
            produse = produse.filter(gramaj__gte=gramaj_min)

        if gramaj_max is not None:
            produse = produse.filter(gramaj__lte=gramaj_max)

        if origine:
            produse = produse.filter(origine__icontains=origine)

        if descriere:
            produse = produse.filter(descriere__icontains=descriere)

        if conditii_pastrare:
            produse = produse.filter(
                conditii_pastrare__icontains=conditii_pastrare
            )

        if magazine:
            produse = produse.filter(magazine__in=magazine)

        if ambalaje:
            produse = produse.filter(ambalaje__in=ambalaje)

        if metode_conservare:
            produse = produse.filter(
                metode_conservare__in=metode_conservare
            )

        produse = produse.distinct()

    paginator = Paginator(
        produse,
        form.cleaned_data.get("produse_pe_pagina", 12)
        if form.is_valid()
        else 12
    )

    pagina = request.GET.get("page")
    produse_pagina = paginator.get_page(pagina)

    if not produse_pagina:
        messages.warning(
            request,
            "Nu au fost gasite produse in aceasta categorie cu filtrele selectate."
        )

    return render(request, "produse_categorie.html", {
        "categorie": categorie,
        "form": form,
        "produse": produse_pagina,
        "coloane": form.cleaned_data.get("coloane", 3)
        if form.is_valid()
        else 3
    })

def istoric(request):
    return render(request, "istoric.html")

def contact(request):
    return render(request, "contact.html")


def cos_virtual(request):
    return render(request, "cos_virtual.html")


def statistici_pagini():
    statistici = {}
    for a in accesari:
        pagina = a.pagina()
        statistici[pagina] = statistici.get(pagina, 0) + 1
    if not statistici:
        return ""
    minim = min(statistici.values())
    maxim = max(statistici.values())
    pagini_minim = [
        p for p, nr in statistici.items() if nr == minim
    ]
    pagini_maxim = [
        p for p, nr in statistici.items() if nr == maxim
    ]
    return (
        f"<p>Pagina cea mai puțin accesată: "
        f"{', '.join(pagini_minim)} ({minim} accesări)</p>"
        f"<p>Pagina cea mai mult accesată: "
        f"{', '.join(pagini_maxim)} ({maxim} accesări)</p>"
    )

def log(request):
    Accesare(request)
    html = "<h1>Jurnalul accesărilor</h1>"
    ultimele = request.GET.get("ultimele")
    lista = accesari.copy()
    nr_total = request.GET.get("accesari")

    if nr_total == "detalii":
        html += "<h2>Detaliile accesărilor</h2><ul>"
        for a in accesari:
            html += f"<li>{a.data('%A, %d %B %Y %H:%M:%S')}</li>"
        html += "</ul>"
    elif nr_total == "nr":
        html += f"<p>Număr total de accesări: {len(accesari)}</p>"
        
    iduri = request.GET.getlist("iduri")
    if iduri:
        lista_iduri = []
        for grup in iduri:
            for id_text in grup.split(","):
                if not id_text.isdigit():
                    return HttpResponse("Eroare: ID-urile trebuie să fie numere întregi.")
                id_accesare = int(id_text)
                dubluri = request.GET.get("dubluri", "false").lower() == "true"
                if dubluri or id_accesare not in lista_iduri:
                    lista_iduri.append(id_accesare)
        lista = [
            a for id_accesare in lista_iduri
            for a in accesari
            if a.id == id_accesare
        ]

    if ultimele is not None:
        if not ultimele.isdigit():
            return HttpResponse(
                "Eroare: ultimele trebuie să fie un număr întreg nenegativ."
            )
        n = int(ultimele)
        if n > len(lista):
            k = len(lista)
            html += (
                f"<p>Exista doar {k} accesari "
                f"fata de {n} accesari cerute</p>"
            )
        else:
            lista = lista[-n:] if n > 0 else []

    html += "<ul>"
    for a in reversed(lista):
        html += f"<li>{a}</li>"
    html += "</ul>"


    tabel = request.GET.get("tabel")
    if tabel:
        if tabel == "tot":
            coloane = ["id", "ip", "url", "parametri", "data"]
        else:
            coloane = [c.strip() for c in tabel.split(",")]
        proprietati = {
            "id": lambda a: a.id,
            "ip": lambda a: a.ip_client,
            "url": lambda a: a.url(),
            "pagina": lambda a: a.pagina(),
            "parametri": lambda a: a.lista_parametri(),
            "data": lambda a: a.data("%d-%m-%Y %H:%M:%S"),
        }
        if any(c not in proprietati for c in coloane):
            return HttpResponse("Eroare: coloana cerută nu există.")
        html += "<h2>Tabel accesări</h2><table border='1'>"
        html += "<tr>"
        for c in coloane:
            html += f"<th>{c}</th>"
        html += "</tr>"
        for a in lista:
            html += "<tr>"
            for c in coloane:
                html += f"<td>{proprietati[c](a)}</td>"
            html += "</tr>"
        html += "</table>"

    html+=statistici_pagini()

    parametri = request.GET
    html += "<h2>Parametri</h2>"
    html += f"<p>Număr de parametri: {len(parametri)}</p>"
    html += "<ul>"
    for nume in parametri.keys():
        html += f"<li>{nume}</li>"
    html += "</ul>"

    return render(request,"log.html",{
        'continut':html
    })



def despre(request):
    Accesare(request)
    messages.debug(request, "Pagina Despre a fost accesata.")
    messages.error(request, "Mesaj demonstrativ de tip error.")
    return render(request, "despre.html")

def detalii_accesare(request, id):
    for a in accesari:
        if a.id == int(id):
            html = f"""
                <h1>Detalii accesare {a.id}</h1>
                <ul>
                    <li>ID: {a.id}</li>
                    <li>IP client: {a.ip_client}</li>
                    <li>URL: {a.url()}</li>
                    <li>Pagina: {a.pagina()}</li>
                    <li>Data: {a.data("%A, %d %B %Y %H:%M:%S")}</li>
                    <li>Parametri: {a.lista_parametri()}</li>
                </ul>
            """
            return HttpResponse(html)
    return HttpResponse("Nu există o accesare cu acest ID.")

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
def ambalaje(request):
    nrPagina=request.GET.get("pagina")
    # veti trata situatia in care nu e dat un numar intreg
    produse = Ambalaj.objects.all()
    paginator = Paginator(produse, 5)
    mesajEroare=None
    try:
        obPagina = paginator.get_page(nrPagina)
    except EmptyPage:
        obPagina=None
        mesajEroare = "Nu mai sunt produse"
    return render(request, 'ambalaje.html',
                    {
                        'pagina': obPagina,
                        'eroare': mesajEroare
                    }
    )

def trimite_email():
    send_mail(
        subject='Salutare!',
        message='Salut. Poti sa imi dai 3000 de euro?',
        html_message='<h1>Salut</h1><p>Poti sa imi dai 3000 de euro?</p>',
        from_email=None,
        recipient_list=['bugeacalex10@gmail.com','barutradu@gmail.com','program.antrenament.ic@gmail.com'],
        fail_silently=False,
    )

def in_lucru(request):
    Accesare(request)
    return render(request,"in_lucru.html")

def genereaza_pdf(request):
    html = render_to_string("pdf_lab_10.html")
    pdf = HTML(
        string = html,
        base_url = request.build_absolute_uri("/")
    ).write_pdf()
    response = HttpResponse(pdf, content_type = "application/pdf")
    response["Content-Disposition"] = 'attachment; filename = "document.pdf"'

    return response