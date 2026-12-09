
def date_firma(request):
    date = {
        "nume_firma": "BUGcelarie",
        "an_infiintare": 2020,
        "telefon_firma": "0722000000",
        "adresa_sediu": "București, România",
        "email_firma": "alexbugeac.johon@gmail.com",
        "descriere_firma": "Magazin de carne și produse proaspete"
    }

    return {
        "date_firma": date,
        "ip_user": getattr(request, "ip", "Necunoscut")
    }
