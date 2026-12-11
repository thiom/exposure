# exposure

[![CI](https://github.com/thiom/exposure/workflows/CI/badge.svg)](https://github.com/thiom/exposure/actions/workflows/ci.yaml)

## Lyhyt kuvaus

Exposure on sovellus valokuvien jakamiseen. Monista muista kuvasovelluksista
poiketen sovellukseen on sisällytetty lähinnä sellaisia ominaisuuksia, jotka
tukevat ammattimaisen tai vakavasti valokuvaukseen suhtautuvan käyttäjän
tarpeita. Erityisesti pyrkimys on tarjota visuaalisesti minimalistinen alusta
erilaisten valokuvakokoelmien luomiseen.

## Arkkitehtuuri

Katso [arkkitehtuurikuvaus](docs/arkkitehtuurikuvaus/README.md).

## Sovelluksen toiminnot

* Käyttäjä pystyy luomaan tunnuksen sekä kirjautumaan sisään ja ulos.
* Käyttäjä pystyy lisäämään, muokkaamaan ja poistamaan omia kuviaan (JPEG,
  enintään 50 Mt).
* Kuvaan on mahdollista liittää:
  - lyhyt kuvaus
  - tietoja kamerasta, objektiivista sekä näiden asetuksista
  - luokitteluja (genre, medium ja color), joiden vaihtoehdot on määritelty
    tietokannassa
  - tägejä eli kuvaan liitettäviä termejä, joiden avulla voi löytää muita
    samankaltaisia kuvia
* Kirjautunut käyttäjä pystyy kommentoimaan omia ja muiden käyttäjien kuvia.
* Käyttäjä pystyy luomaan, muokkaamaan sekä poistamaan omista kuvistaan
  koostuvia kokoelmia. Kokoelmalla on otsikko, kuvaus ja kuvat valitussa
  järjestyksessä.
* Kuvat ja kokoelmat lisätään yläpalkin `add`-sivulta.
* Käyttäjä näkee kaikkien käyttäjien uusimmat kuvat ja kokoelmat
  (`latest`-sivu) sekä jokaisen tägin kuvat. Uusimpien kuvien sivun
  `all tags` -valikko näyttää kaikki tägit yleisimmästä alkaen.
* Kuvan sivulla kuvan voi avata klikkaamalla koko ikkunan kokoiseksi.
* Jokaisella käyttäjällä on käyttäjäsivu, joka näyttää tilastoja (mm. kuvien,
  kokoelmien ja kommenttien määrät sekä luokittelujen jakauman) ja käyttäjän
  kuvat ja kokoelmat.
* Käyttäjä pystyy etsimään omia ja muiden käyttäjien kuvia kuvausten tai
  tägien perusteella sekä kokoelmia otsikon tai kuvauksen perusteella.
* Pitkät listat ja hakutulokset on sivutettu (20 kohdetta sivulla).
* Sivuston värit voi vaihtaa yläpalkista vaaleista (`light`) tummiin
  (`dark`). Valinta tallentuu evästeeseen, eikä se vaadi kirjautumista.
* Sovellus ei käytä JavaScriptiä.

## Sovelluksen asennus ja käynnistys

Sovellus vaatii Python 3.9:n tai uudemman sekä `sqlite3`-komentorivityökalun. Debianissa ja
Ubuntussa tarvitaan lisäksi paketti `python3-venv` (`sudo apt install python3-venv`).
Ohjeet on kirjoitettu macOS:lle ja Linuxille.

### Käynnistys yhdellä komennolla

```
$ ./run.sh
```

Skripti luo tarvittaessa virtuaaliympäristön (`venv`), asentaa Flaskin, luo tietokannan
`database.db` tiedostosta `schema.sql` ja käynnistää sovelluksen osoitteeseen
http://127.0.0.1:5001. Portin voi vaihtaa muuttujalla `PORT` (esim. `PORT=8000 ./run.sh`), ja
Flaskin valinnat välitetään eteenpäin (esim. `./run.sh --debug`).

### Käynnistys käsin

Luo virtuaaliympäristö ja ota se käyttöön:

```
$ python3 -m venv venv
$ source venv/bin/activate
```

Asenna `flask`-kirjasto:

```
$ pip install flask
```

Luo tietokanta ja sen taulut:

```
$ sqlite3 database.db < schema.sql
```

Käynnistä sovellus:

```
$ flask run --port 5001
```

Sovellus on nyt käytettävissä osoitteessa http://127.0.0.1:5001.

## Suuri tietomäärä

Sovellusta on testattu suurella tietomäärällä skriptin `seed.py` avulla. Skripti
täyttää tyhjän tietokannan seuraavasti:

| Taulu | Rivejä |
| --- | --- |
| `users` | 1 000 |
| `photos` | 100 000 (sama 18 × 12 px kuva, noin 800 tavua) |
| `comments` | 1 000 000 |
| `tags` / `photo_tags` | 1 000 / 300 000 |
| `photo_classes` | 200 000 |
| `collections` / `collection_photos` | 10 000 / 100 000 |

Tietokannan koko on noin 200 Mt (ilman indeksejä noin 164 Mt), ja skriptin
ajo kestää alle 10 sekuntia.
Kaikkien käyttäjien (`user1`–`user1000`) salasana on `secret-password`.

Skriptiä ei kannata ajaa omaan tietokantaan, koska se vaatii tyhjän
tietokannan. Siirrä oma tietokanta talteen ja luo uusi:

```
$ mv database.db database.db.backup
$ sqlite3 database.db < schema.sql
$ python3 seed.py
$ ./run.sh
```

### Tulokset

Sivujen latausajat mitattiin Flaskin testiasiakkaalla. Jokainen sivu ladattiin
viisi kertaa, ja taulukossa on mediaani. Mittaus tehtiin MacBook Prolla (Apple
M1 Pro, Python 3.12, SQLite 3.54) `seed.py`:n luomalla tietokannalla kahdesti:
ensin ilman `schema.sql`:n indeksejä (`CREATE INDEX` -rivit poistettuina) ja
sitten indeksien kanssa. Mittauskoodi ei ole repositoriossa.

| Sivu | Ilman indeksejä | Indeksien kanssa |
| --- | --- | --- |
| `/latest` (uusimmat kuvat, sivu 1) | 0,177 s | 0,018 s |
| `/latest/2500` (viimeinen sivu) | 0,212 s | 0,017 s |
| `/photo/50000` (kuva ja sen kommentit) | 0,041 s | 0,001 s |
| `/user/1` (käyttäjäsivu: tilastot ja kuvat) | 1,408 s | 0,001 s |
| `/user/1/collections` | 1,305 s | 0,002 s |
| `/tag/1` (tagin kuvat) | 0,018 s | 0,002 s |
| `/collections` (uusimmat kokoelmat) | 0,027 s | 0,001 s |
| `/search?query=photo 12345` (kuvahaku) | 0,220 s | 0,231 s |

* **Käyttäjäsivu** oli ilman indeksejä selvästi hitain. Sen tilastot laskevat
  käyttäjän kuviin saadut ja käyttäjän kirjoittamat kommentit. Ilman indeksejä
  kumpikin käy läpi kaikki miljoona kommenttia, ja saatujen kommenttien laskenta
  hakee lisäksi jokaisen kommentin kuvan. Indeksit `idx_user_photos`,
  `idx_photo_comments` ja `idx_user_comments` lyhensivät ajan noin
  1,5 sekunnista millisekuntiin.
* **Latest-sivut** järjestävät kuvat lisäysajan mukaan. Ilman indeksiä SQLite
  järjestää kaikki 100 000 kuvaa jokaisella latauksella. Indeksi
  `idx_photos_added` antaa kuvat valmiiksi järjestyksessä, joten sivu luetaan
  suoraan indeksistä. Lisäksi sivu laskee `all tags` -valikkoa varten jokaisen
  tägin kuvien määrän (`tags.get_all_tags`). Indeksin `idx_tag_photos` ansiosta
  laskenta lukee vain indeksiä eikä itse taulua, mutta se käy silti läpi kaikki
  300 000 tägin ja kuvan yhteyttä. Siksi latest-sivu on indeksien kanssa
  hieman muita sivuja hitaampi (noin 0,02 s).
* **Kuvan sivu** hakee kuvan kommentit, mikä vaatii ilman indeksiä
  `idx_photo_comments` koko kommenttitaulun läpikäynnin.
* **Kuvahaku** ei nopeutunut, koska se etsii hakusanaa mistä kohtaa tahansa
  kuvausta ja tagia (`LIKE '%sana%'`), eikä tavallinen indeksi auta siihen.
  Haku käy aina läpi kaikki kuvat ja tagit, mutta 100 000 kuvalla se kestää
  silti alle 0,3 sekuntia. Hakutulokset sivutetaan, joten sivulle haetaan
  enintään 20 kuvaa.

Taulujen `UNIQUE`-rajoitteet (esim. `photo_tags (photo_id, tag_id)`) luovat
SQLitessa automaattisesti oman indeksinsä, joten ne olivat käytössä myös
mittauksessa ilman indeksejä.

## Testien suorittaminen

### Kaikki testit yhdellä komennolla

```
$ ./test.sh
```

Skripti ajaa yksikkötestit, Robot Framework -testit ja pylintin ja asentaa tarvittavat työkalut
virtuaaliympäristöön. Sen voi ajaa myös osissa: `./test.sh unit`, `./test.sh robot` tai
`./test.sh lint`. Yhden testitiedoston voi ajaa antamalla sen nimen, esim.
`./test.sh tests.test_comments`. Jokainen osa asentaa vain omat työkalunsa.

| Osa | Vaatii |
| --- | --- |
| `unit` | Python 3.9 |
| `lint` | Python 3.10 |
| `robot` | Python 3.11 ja `curl` |

Robot-testit käynnistävät oman testipalvelimen porttiin 5002 (vaihdettavissa muuttujalla
`PORT`). Ensimmäisellä kerralla skripti lataa testiselaimen (Chromium). Linuxilla Chromium voi
tarvita järjestelmäkirjastoja, jotka asennetaan sudo-oikeuksin komennolla
`WITH_DEPS=1 ./test.sh robot`.

### Yksikkötestit käsin

Testit käyttävät Pythonin omaa `unittest`-kirjastoa sekä Flaskin testiasiakasta, eivätkä ne
koske tiedostoon `database.db` (jokainen testi luo oman väliaikaisen tietokannan). Suorita testit
projektin juurikansiossa virtuaaliympäristön ollessa käytössä:

```
$ python3 -m unittest
```

Mikäli kansio `test_photos` löytyy, testit lähettävät sovellukseen myös sen sisältämän oikean kuvan.

### Robot Framework -testit

Kansiossa `story_tests` on [Robot Framework](https://robotframework.org/) -testit, jotka
käyttävät sovellusta oikealla selaimella (Browser-kirjasto ja Chromium). Robot Framework on vain
testityökalu, eikä sovellus itse käytä sitä. Asenna testityökalut ja testiselain
virtuaaliympäristöön:

```
$ pip install robotframework robotframework-browser robotframework-browser-batteries
$ rfbrowser install chromium
```

Paketti `robotframework-browser-batteries` tuo mukanaan Browser-kirjaston tarvitseman
Node.js-ympäristön, joten Node.js:ää ei tarvitse asentaa erikseen.

Käynnistä testipalvelin yhdessä terminaalissa. Se käyttää omaa tietokantaansa
`robot_test.db` eikä koske tiedostoon `database.db`:

```
$ python3 story_tests/server.py
```

Aja testit toisessa terminaalissa:

```
$ robot --variable HEADLESS:true story_tests
```

Ilman muuttujaa `HEADLESS:true` selain avautuu näkyviin ja testit etenevät hitaasti, jolloin niitä
voi seurata. Tulokset tallentuvat tiedostoihin `report.html` ja `log.html`.

## Koodin laadun tarkistus

Koodin tyyli tarkistetaan [Pylint](https://pylint.readthedocs.io/)-työkalulla. Pylint on vain
kehitystyökalu, eikä sovellus itse käytä sitä. Asenna se virtuaaliympäristöön ja aja tarkistus
projektin juurikansiossa:

```
$ pip install pylint
$ pylint *.py tests story_tests
```

Asetukset ovat tiedostossa `.pylintrc`. Pylintin oletussäännöistä on poistettu käytöstä vain
tietoiset tyylivalinnat (esimerkiksi docstring-kommenttien puuttuminen), ja jokaiselle on
perustelu tiedostossa.

[Pylint-raportti](pylint-report.md) näyttää Pylintin palautteen oletusasetuksilla ja perustelee,
miksi ilmoituksia ei ole korjattu.
