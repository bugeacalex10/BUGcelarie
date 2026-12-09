from django import forms
from .models import Produs, Categorie, Magazin, Ambalaj, Conservare


class FiltrareProduseForm(forms.Form):
    nume = forms.CharField(
        required=False,
        label="Nume produs",
        max_length=100
    )

    pret_min = forms.DecimalField(
        required=False,
        label="Pret minim",
        min_value=0
    )

    pret_max = forms.DecimalField(
        required=False,
        label="Pret maxim",
        min_value=0
    )

    gramaj_min = forms.IntegerField(
        required=False,
        label="Gramaj minim (g)",
        min_value=0
    )

    gramaj_max = forms.IntegerField(
        required=False,
        label="Gramaj maxim (g)",
        min_value=0
    )

    origine = forms.CharField(
        required=False,
        label="Origine",
        max_length=100
    )

    descriere = forms.CharField(
        required=False,
        label="Descriere",
        widget=forms.TextInput()
    )

    conditii_pastrare = forms.CharField(
        required=False,
        label="Conditii de pastrare",
        widget=forms.TextInput()
    )

    categorie = forms.ModelChoiceField(
        queryset=Categorie.objects.all(),
        required=False,
        label="Categorie"
    )

    magazine = forms.ModelMultipleChoiceField(
        queryset=Magazin.objects.all(),
        required=False,
        label="Magazine",
        widget=forms.CheckboxSelectMultiple
    )

    ambalaje = forms.ModelMultipleChoiceField(
        queryset=Ambalaj.objects.all(),
        required=False,
        label="Ambalaje",
        widget=forms.CheckboxSelectMultiple
    )

    metode_conservare = forms.ModelMultipleChoiceField(
        queryset=Conservare.objects.all(),
        required=False,
        label="Metode de conservare",
        widget=forms.CheckboxSelectMultiple
    )

    produse_pe_pagina = forms.ChoiceField(
        choices=[
            (12, "12"),
            (24, "24"),
            (36, "36"),
        ],
        initial=12,
        label="Produse pe pagina",
        help_text="Schimbarea numarului de produse pe pagina poate duce la revederea sau omiterea unor produse atunci cand navighezi intre pagini."
    )

    coloane = forms.ChoiceField(
        choices=[
            (1, "1 coloana"),
            (2, "2 coloane"),
            (3, "3 coloane"),
        ],
        initial=3,
        label="Coloane in grid"
    )

    def clean_nume(self):
        nume = self.cleaned_data.get("nume")
        if nume and len(nume) < 2:
            raise forms.ValidationError("Numele produsului trebuie sa aiba cel putin 2 caractere.")
        return nume


    def clean(self):
        cleaned_data = super().clean()

        pret_min = cleaned_data.get("pret_min")
        pret_max = cleaned_data.get("pret_max")

        if pret_min is not None and pret_max is not None and pret_min > pret_max:
            raise forms.ValidationError("Pretul minim nu poate fi mai mare decat pretul maxim.")

        gramaj_min = cleaned_data.get("gramaj_min")
        gramaj_max = cleaned_data.get("gramaj_max")

        if gramaj_min is not None and gramaj_max is not None and gramaj_min > gramaj_max:
            raise forms.ValidationError("Gramajul minim nu poate fi mai mare decat gramajul maxim.")

        return cleaned_data

    def __init__(self, *args, categorie_fixa=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.categorie_fixa = categorie_fixa

        if categorie_fixa:
            self.fields["categorie"].initial = categorie_fixa
            self.fields["categorie"].widget = forms.HiddenInput()

    def clean_categorie(self):
        categorie = self.cleaned_data.get("categorie")

        if self.categorie_fixa and categorie and categorie != self.categorie_fixa:
            raise forms.ValidationError(
                "Nu poti modifica categoria pe pagina acesteia."
            )

        return categorie