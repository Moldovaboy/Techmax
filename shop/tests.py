import json
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Adresse, Artikel, BestellteArtikel, Bestellung, Kunde


class BestellungTests(TestCase):
    def setUp(self):
        self.benutzer = User.objects.create_user(username='kunde', password='testpass123')
        self.kunde = Kunde.objects.create(benutzer=self.benutzer, name='Testkunde')
        self.artikel = Artikel.objects.create(name='Testartikel', preis=10)
        self.bestellung = Bestellung.objects.create(kunde=self.kunde, erledigt=False)
        BestellteArtikel.objects.create(
            bestellung=self.bestellung,
            artikel=self.artikel,
            menge=1,
        )
        self.client.login(username='kunde', password='testpass123')

    def test_bestellung_wird_abgeschlossen_und_bestaetigt(self):
        daten = {
            'benutzerdaten': {'gesamtpreis': '10.00'},
            'lieferadresse': {
                'adresse': 'Teststraße 1',
                'plz': '12345',
                'stadt': 'Teststadt',
                'land': 'Deutschland',
            },
        }

        response = self.client.post(
            reverse('bestellen'),
            data=json.dumps(daten),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.bestellung.refresh_from_db()
        self.assertTrue(self.bestellung.erledigt)
        self.assertTrue(self.bestellung.auftrags_id)
        self.assertEqual(
            response.json()['auftrags_id'],
            str(self.bestellung.auftrags_id),
        )
        self.assertTrue(Adresse.objects.filter(bestellung=self.bestellung).exists())
        self.assertContains(
            self.client.get(reverse('shop')),
            'Vielen Dank für Ihre',
        )

    def test_nicht_eingeloggte_bestellung_wird_abgelehnt(self):
        self.client.logout()

        response = self.client.post(
            reverse('bestellen'),
            data=json.dumps({'lieferadresse': {}}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 401)
        self.bestellung.refresh_from_db()
        self.assertFalse(self.bestellung.erledigt)
