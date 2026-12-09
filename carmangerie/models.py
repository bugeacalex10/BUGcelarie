from django.db import models

# Create your models here.


class Ambalaj(models.Model):
    id_ambalaj = models.AutoField(primary_key=True)

    nume = models.CharField(
        max_length=30,
        unique=True,
        error_messages={
            "unique": "Un ambalaj cu acest nume există deja.",
            "max_length": "Numele ambalajului poate avea maximum 20 de caractere."
        },
        help_text="Introdu un nume distinct pentru ambalaj."
    )

    MATERIALE = [
        ('plastic', 'Plastic'),
        ('hartie', 'Hartie'),
        ('carton', 'Carton'),
    ]

    material = models.CharField(
        max_length=30,
        choices=MATERIALE,
        default='plastic',
        help_text="Alege materialul din care este fabricat ambalajul."
    )

    pret = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Prețul ambalajului, exprimat în lei."
    )

    capacitate = models.DecimalField(
        max_digits=5,
        decimal_places=3,
        help_text="Capacitatea ambalajului, exprimată în kilograme."
    )

    reciclabil = models.BooleanField(default=False)

    descriere = models.TextField(
            null=True,
            blank=True,
            help_text="Detalii suplimentare despre ambalaj."
        )

    def __str__(self):
        return self.nume

    class Meta:
        verbose_name_plural = "Ambalaje"
        indexes = [
            models.Index(fields=["material"], name="ambalaj_material_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name="ambalaj_pret_pozitiv"
            ),
            models.CheckConstraint(
                condition=models.Q(capacitate__gt=0),
                name="ambalaj_capacitate_pozitiva"
            ),
        ]


class Categorie(models.Model):
    id_categorie = models.AutoField(primary_key=True)
    nume = models.CharField(
        max_length=50,
        unique=True,
        help_text="Numele categoriei de produse.",
        error_messages={
            "unique": "Există deja o categorie cu acest nume.",
            "max_length": "Numele categoriei poate avea maximum 50 de caractere."
        }
    )
    descriere = models.TextField(
        null=True,
        blank=True,
        help_text="Descrierea categoriei."
    )
    culoare = models.CharField(
        max_length=30,
        default="Verde",
        blank=True,
        help_text="Culoarea asociată categoriei."
    )
    imagine = models.ImageField(
        upload_to="categorii/",
        null=True,
        blank=True
    )
    tip_carne = models.CharField(
        max_length=30,
        choices=[
            ("pui", "Pui"),
            ("porc", "Porc"),
            ("vita", "Vită"),
            ("oaie", "Oaie"),
            ("curcan", "Curcan"),
            ("rata", "Rață"),
        ],
        default="pui"
    )

    def __str__(self):
        return self.nume

    class Meta:
        indexes = [
            models.Index(fields=["tip_carne"], name="categorie_tipcarne_idx"),
        ]
        verbose_name_plural = "Categorii"
        ordering = ["nume"]


class Conservare(models.Model):
    id_conservare = models.AutoField(primary_key=True)

    METODE = [
        ("refrigerare", "Refrigerare"),
        ("congelare", "Congelare"),
        ("afumare", "Afumare"),
        ("uscare", "Uscare"),
    ]

    metoda = models.CharField(
        max_length=30,
        choices=METODE,
        help_text="Metoda folosită pentru conservarea produsului."
    )

    temperatura = models.IntegerField(
        help_text="Temperatura recomandată în grade Celsius."
    )

    durata_zile = models.PositiveIntegerField(
        help_text="Durata de păstrare în zile."
    )

    descriere = models.TextField(
        null=True,
        blank=True,
        help_text="Detalii suplimentare despre metoda de conservare."
    )

    def __str__(self):
        return self.metoda

    class Meta:
        indexes = [
            models.Index(fields=["metoda"], name="conservare_metoda_idx"),
        ]
        verbose_name_plural = "Metode de conservare"
        ordering = ["metoda"]


class Magazin(models.Model):
    id_magazin = models.AutoField(primary_key=True)

    denumire = models.CharField(
        max_length=100,
        unique=True,
        help_text="Denumirea magazinului.",
        error_messages={
            "unique": "Există deja un magazin cu această denumire.",
            "max_length": "Denumirea magazinului poate avea maximum 100 de caractere."
        }
    )

    adresa = models.CharField(
        max_length=200,
        help_text="Adresa la care se află magazinul."
    )

    program = models.CharField(
        max_length=100,
        help_text="Programul de funcționare al magazinului."
    )

    telefon = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        help_text="Numărul de telefon al magazinului."
    )
    email = models.EmailField(
        max_length=254,
        null=True,
        blank=True,
        unique=True,
        help_text="Adresa de email a magazinului.",
        error_messages={
            "unique": "Această adresă de email este deja folosită.",
            "invalid": "Introdu o adresă de email validă."
        }
    )

    descriere = models.TextField(
        null=True,
        blank=True,
        help_text="Descriere suplimentară a magazinului."
    )

    def __str__(self):
        return self.denumire

    class Meta:
        indexes = [
            models.Index(fields=["denumire"], name="magazin_denumire_idx"),
            models.Index(fields=["adresa"], name="magazin_adresa_idx"),
        ]
        verbose_name_plural = "Magazine"
        ordering = ["denumire"]


class Raion(models.Model):
    id_magazin = models.ForeignKey(
        Magazin,
        on_delete=models.CASCADE,
        verbose_name="Magazin"
    )
    nr_raion = models.PositiveIntegerField()

    denumire = models.CharField(
        max_length=100,
        help_text="Denumirea raionului."
    )

    descriere = models.TextField(
        null=True,
        blank=True,
        help_text="Descrierea raionului și a produselor comercializate."
    )

    suprafata = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text="Suprafața raionului în metri pătrați."
    )

    def __str__(self):
        return f"{self.denumire} - {self.id_magazin}"

    class Meta:
        indexes = [
            models.Index(fields=["denumire"], name="raion_denumire_idx"),
            models.Index(fields=["suprafata"], name="raion_suprafata_idx"),
        ]
        verbose_name_plural = "Raioane"
        ordering = ["id_magazin", "nr_raion"]
        constraints = [
            models.UniqueConstraint(
                fields=["id_magazin", "nr_raion"],
                name="raion_unic_in_magazin"
            ),
            models.CheckConstraint(
                condition=models.Q(nr_raion__gt=0),
                name="raion_numar_pozitiv"
            ),
            models.CheckConstraint(
                condition=models.Q(suprafata__gt=0),
                name="raion_suprafata_pozitiva"
            ),
        ]


class Produs(models.Model):
    id_produs = models.AutoField(primary_key=True)

    nume = models.CharField(
        max_length=100,
        unique=True,
        help_text="Denumirea produsului.",
        error_messages={
            "unique": "Există deja un produs cu acest nume.",
            "max_length": "Numele produsului poate avea maximum 100 de caractere."
        }
    )

    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text="Prețul produsului în lei."
    )

    gramaj = models.PositiveIntegerField(
        help_text="Greutatea produsului în grame."
    )

    origine = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Originea produsului."
    )

    descriere = models.TextField(
        null=True,
        blank=True,
        help_text="Descrierea produsului."
    )

    conditii_pastrare = models.TextField(
        null=True,
        blank=True,
        help_text="Condițiile recomandate de păstrare."
    )

    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name="produse"
    )

    magazine = models.ManyToManyField(
        Magazin,
        related_name="produse"
    )

    ambalaje = models.ManyToManyField(
        Ambalaj,
        related_name="produse"
    )

    metode_conservare = models.ManyToManyField(
        Conservare,
        related_name="produse"
    )

    imagine = models.ImageField(
        upload_to="produse/",
        null=True,
        blank=True
    )

    data_adaugare = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.nume

    class Meta:
        indexes = [
            models.Index(fields=["pret"], name="produs_pret_idx"),
        ]
        verbose_name_plural = "Produse"
        ordering = ["nume"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name="produs_pret_pozitiv"
            ),
            models.CheckConstraint(
                condition=models.Q(gramaj__gt=0),
                name="produs_gramaj_pozitiv"
            ),
        ]
