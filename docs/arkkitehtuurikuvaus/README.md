# Arkkitehtuurikuvaus

Tämä dokumentti kuvaa, miten sovellus toimii, miten se on toteutettu ja miksi.
Asennus- ja käynnistysohjeet ovat repositorion juuren `README.md`:ssä.

## 1. Yleiskuva

Exposure on Flask-sovellus valokuvien jakamiseen. Käyttäjä lisää kuviaan
(JPEG), liittää niihin kuvauksen, kamera- ja objektiivitiedot, luokittelut
(genre, medium, color) sekä tageja ja kokoaa niistä kokoelmia. Kuvia ja kokoelmia voi selata ja hakea ilman
kirjautumista. Jokaisella käyttäjällä on käyttäjäsivu, jolla näkyvät hänen
tilastonsa, kuvansa ja kokoelmansa. Kirjautunut käyttäjä voi myös kommentoida
kenen tahansa kuvia.

## 2. Tekniikka

| Osa | Valinta | Peruste |
| --- | --- | --- |
| Web-kehys | Flask 3 | Kurssin vaatimus |
| Tietokanta | SQLite (Pythonin `sqlite3`-moduuli) | Kurssin vaatimus, ei vaadi palvelinta |
| Tietokantakerros | SQL käsin, apufunktiot `db.py`:ssä | Kurssin vaatimus: ei ORM:ää, kuten kurssimateriaalissa |
| Riippuvuudet | Vain Flask (`pip install flask`) | Kurssin vaatimus: ei muita asennettavia Python-kirjastoja |
| Käyttöliittymä | HTML-sivut (Jinja), oma CSS | Kurssin vaatimus: ei JavaScriptiä eikä CSS-kirjastoja |
| Testit | `unittest` + Flaskin testiasiakas | Tulevat Pythonin ja Flaskin mukana, eivät vaadi lisäkirjastoja |
| Selaintestit | Robot Framework + Browser-kirjasto (Playwright, Chromium) | Testaa sovellusta oikealla selaimella. Kehitystyökalu (ks. luku 14) |
| Koodin tyyli | Pylint, asetukset `.pylintrc`:ssä | Kehitystyökalu, jota sovellus ei käytä ajon aikana (ks. luku 14) |
| CI | GitHub Actions | Testit, Robot-testit ja pylint ajetaan jokaisella pushilla (ks. luku 14) |
| Salasanat | `werkzeug.security` (hajautus) | Tulee Flaskin mukana |
| Sumea tagihaku | `difflib.SequenceMatcher` | Pythonin standardikirjasto |

Koodin rakenne ja nimeäminen noudattavat kurssin esimerkkisovellusta
(huutokauppa): moduulit `db.py`, `users.py` jne., reitit `app.py`:ssä, funktiot
`require_login()` ja `check_csrf()` sekä virheet `abort(403)`/`abort(404)` ja
`flash()`-ilmoitukset.

## 3. Hakemistorakenne

```
app.py                  reitit, istunto, lomakkeiden käsittely, Jinja-suodattimet
config.py               istuntojen avain ja tietokantatiedoston polku
db.py                   tietokantayhteys: execute(), query(), last_insert_id()
users.py                käyttäjien luonti, kirjautumisen tarkistus ja käyttäjäsivun tilastot
photos.py               kuvat, kuvien tiedot (kamera ym.), kommentit, kuvahaku
tags.py                 tagien normalisointi, lisäys, poisto ja sumea haku
classes.py              kuvien luokittelut (genre, medium, color)
photo_collections.py    kokoelmat ja niiden kuvat, kokoelmahaku
schema.sql              tietokannan taulut, indeksit ja luokittelujen vaihtoehdot
seed.py                 suuren testidatan luonti tehokkuuden mittaamiseen
.pylintrc               pylintin asetukset
.github/workflows/ci.yaml  GitHub Actions: testit ja pylint
templates/              Jinja-sivupohjat (ks. luku 13)
static/main.css         kaikki tyylit
tests/                  unittest-testit (ks. luku 14)
story_tests/            Robot Framework -testit, testipalvelin ja testikuva
run.sh                  käynnistys yhdellä komennolla
test.sh                 testien ajo yhdellä komennolla
database.db             kehitystietokanta (ei versionhallinnassa)
test_photos/            testikuvat käsin kokeilua varten (ei versionhallinnassa)
```

Kerrokset: `app.py` käsittelee HTTP:n, istunnon ja lomakkeet. Moduulit
`users.py`, `photos.py`, `tags.py`, `classes.py` ja `photo_collections.py` sisältävät SQL:n ja
kutsuvat `db.py`:tä. Reiteissä ei ole SQL:ää. Validointi on enimmäkseen
reiteissä kuten esimerkkisovelluksessa. Kuvan tietojen jäsennys on kuitenkin
`photos.py`:ssä (`parse_details`) ja tagien `tags.py`:ssä (`normalize_title`,
`parse_titles`), koska niitä käytetään useammasta reitistä.

Kokoelmamoduulin nimi on `photo_collections.py` eikä `collections.py`, koska
projektin juuressa oleva `collections.py` peittäisi Pythonin
standardikirjaston `collections`-moduulin, ja silloin Flask lakkaisi toimimasta.

## 4. Asetukset

`config.py`:

| Muuttuja | Merkitys |
| --- | --- |
| `secret_key` | Flaskin istuntoevästeen allekirjoitusavain |
| `database` | SQLite-tiedoston polku, oletuksena `database.db` |

* Asetukset ovat Python-tiedostossa kuten kurssimateriaalissa, eivät
  ympäristömuuttujissa. Avain on siis versionhallinnassa. Kurssiprojektissa
  tämä on hyväksyttävää, mutta julkisessa käytössä avain pitäisi vaihtaa ja
  pitää salassa.
* `db.py` lukee polun `config.database` jokaisella yhteydellä. Testit vaihtavat
  sen väliaikaistiedostoon (ks. luku 14).
* `app.config["MAX_CONTENT_LENGTH"]` on 51 Mt: 50 Mt:n kuva ja 1 Mt lomakkeen
  muille kentille. Suurempi pyyntö hylätään jo ennen kuin sitä luetaan.
* `run.sh` luo tarvittaessa virtuaaliympäristön (`venv/`), asentaa Flaskin, luo
  `database.db`:n `schema.sql`:stä, jos tiedostoa ei ole, ja käynnistää
  komennon `flask run` porttiin 5001 (muutettavissa muuttujalla `PORT`).
  Oletusportti ei ole Flaskin 5000, koska macOS:n AirPlay-vastaanotin varaa
  sen. Lisäargumentit välitetään Flaskille (esim. `./run.sh --debug`).
* **Skriptit** (`run.sh`, `test.sh`) on tehty talj-projektin skriptien
  mallin mukaan, ja ne toimivat macOS:llä ja Linuxilla. Ne ovat bashia
  (`set -euo pipefail`) ja toimivat myös macOS:n vanhalla bash 3.2:lla. Ne
  käyttävät vain Pythonin `venv`:iä ja `pip`:iä, eivät esim. uv:tä, koska
  kurssin ohje käyttää niitä. Puuttuvista ohjelmista (`python3`, `sqlite3`,
  `curl`), liian vanhasta Pythonista ja puuttuvasta `python3-venv`-paketista
  annetaan selkeä virheilmoitus.

## 5. Tietokanta

`schema.sql` (lyhennettynä):

```sql
CREATE TABLE users (id, username TEXT UNIQUE, password_hash TEXT, date_time_added TEXT);
CREATE TABLE photos (id, user_id REFERENCES users, image BLOB, description TEXT,
                     camera TEXT, lens TEXT, focal_length REAL, aperture REAL,
                     shutter_speed REAL, date_time_added TEXT);
CREATE TABLE tags (id, title TEXT UNIQUE);
CREATE TABLE photo_tags (id, photo_id REFERENCES photos, tag_id REFERENCES tags,
                         UNIQUE (photo_id, tag_id));
CREATE TABLE classes (id, title TEXT, value TEXT, UNIQUE (title, value));
CREATE TABLE photo_classes (id, photo_id REFERENCES photos, class_id REFERENCES classes,
                            UNIQUE (photo_id, class_id));
CREATE TABLE comments (id, photo_id REFERENCES photos, user_id REFERENCES users,
                       content TEXT, sent_at TEXT);
CREATE TABLE collections (id, user_id REFERENCES users, title TEXT,
                          description TEXT, date_time_added TEXT);
CREATE TABLE collection_photos (id, collection_id REFERENCES collections,
                                photo_id REFERENCES photos, position INTEGER,
                                UNIQUE (collection_id, photo_id));
```

Kaikkien taulujen `id` on `INTEGER PRIMARY KEY`.

* **Kuvat tallennetaan tietokantaan** `BLOB`-sarakkeeseen, kuten
  kurssimateriaalin kuvaesimerkissä. Erillistä tiedostohakemistoa ei
  tarvitse hallita, ja kuvan poisto poistaa myös tiedoston. Listauskyselyt
  hakevat vain `id`:n ja kuvauksen, ja itse kuva haetaan erikseen reitiltä
  `/image/<id>`, joten listaukset eivät lataa kuvadataa muistiin.
* **Tagit ovat oma tauluna** (`tags`), ja kuvat liitetään niihin
  liitostaululla `photo_tags`. `tags.title` on `UNIQUE`, joten samanniminen tagi
  on tietokannassa vain kerran, ja kaikki sitä käyttävät kuvat viittaavat
  samaan riviin.
* **Luokittelut** ovat taulussa `classes`, jonka rivit (esim. `genre` /
  `landscape`) lisätään `schema.sql`:n `INSERT`-lauseilla. Käyttäjä ei voi luoda
  uusia vaihtoehtoja, vaan valitsee niistä. Kuvan valinnat ovat liitostaulussa
  `photo_classes` (ks. luku 8).
* **Kokoelmat** liitetään kuviin liitostaululla `collection_photos`. Sarake
  `position` säilyttää kuvien järjestyksen. Sama kuva voi olla useassa
  kokoelmassa, mutta samassa kokoelmassa vain kerran.
* **Kuvan tiedot:** `camera` ja `lens` ovat tekstiä, polttoväli, aukko ja
  suljinaika lukuja (`REAL`). Tyhjä kenttä on `NULL`. Suljinaika tallennetaan
  nimittäjänä: `250` tarkoittaa 1/250 s ja `0.5` kahta sekuntia (ks. luku 8).
* **Ajat** tallennetaan SQLiten funktiolla `datetime('now')` tekstinä muodossa
  `YYYY-MM-DD HH:MM:SS` (UTC). Tämä muoto järjestyy oikein myös tekstinä.
* **Rajoitteet:** Pituudet, määrät ja pakollisuudet tarkistetaan
  sovelluksessa eikä `NOT NULL`- tai `CHECK`-rajoitteilla, kuten
  kurssimateriaalissa. Tietokanta takaa uniikkiuden (`UNIQUE`) ja viiteavaimet:
  `db.py` asettaa jokaiselle yhteydelle `PRAGMA foreign_keys = ON`.
* **Poistot tehdään käsin** oikeassa järjestyksessä eikä `ON DELETE CASCADE`
  -määreillä. Kun kuva poistetaan, `photos.remove_photo()` poistaa ensin sen
  tagiliitokset, luokittelut, kommentit ja kokoelmaliitokset, sitten kuvan, ja lopuksi
  käyttämättömät tagit ja tyhjiksi jääneet kokoelmat (ks. luvut 9 ja 11).

Indeksit:

| Indeksi | Käyttö |
| --- | --- |
| `idx_user_photos` (`photos.user_id`) | käyttäjäsivun kuvat, kuvamäärän raja |
| `idx_photos_added` (`photos.date_time_added`) | latest-näkymä |
| `idx_tag_photos` (`photo_tags.tag_id`) | tagin kuvat, tagien kuvamäärät (`all tags`) |
| `idx_photo_classes` (`photo_classes.photo_id`) | kuvan luokittelut |
| `idx_photo_comments` (`comments.photo_id`) | kuvan kommentit |
| `idx_user_comments` (`comments.user_id`) | käyttäjäsivun kirjoitettujen kommenttien määrä |
| `idx_collection_photos` (`collection_photos.collection_id`) | kokoelman kuvat ja kansikuva |
| `idx_photo_collections` (`collection_photos.photo_id`) | kuvan poisto |
| `idx_user_collections` (`collections.user_id`) | käyttäjäsivun kokoelmat, kokoelmamäärän raja |
| `idx_collections_added` (`collections.date_time_added`) | latest-kokoelmat |

Indeksien vaikutus on mitattu `seed.py`:n luomalla suurella tietokannalla
(100 000 kuvaa, miljoona kommenttia). Tulokset ovat juuren `README.md`:n
luvussa *Suuri tietomäärä*. Esimerkiksi käyttäjäsivun lataus nopeutui
indeksien ansiosta noin 1,5 sekunnista millisekuntiin.

**Migraatioita ei ole.** Tietokanta luodaan komennolla
`sqlite3 database.db < schema.sql`. Jos skeema muuttuu, vanha tietokanta on
joko luotava uudelleen (data häviää) tai päivitettävä käsin `ALTER TABLE`
-lauseilla. Esimerkiksi vaiheessa 3 lisättiin `collections.date_time_added` ja
kolme indeksiä, luokittelujen myötä taulut `classes` ja `photo_classes`
vaihtoehtoineen ja käyttäjäsivujen myötä `users.date_time_added` ja indeksi
`idx_user_comments`. Sarake oli aluksi nimeltään `created_at`, ja se
nimettiin uudelleen muiden aikasarakkeiden mukaiseksi (`ALTER TABLE users
RENAME COLUMN created_at TO date_time_added`). Testit eivät huomaa vanhaa tietokantaa, koska ne luovat aina
uuden tietokannan `schema.sql`:stä.

## 6. Reitit

Merkinnät: *login* = vaatii kirjautumisen (muuten 403), *CSRF* = lomakkeen
`csrf_token` tarkistetaan (muuten 403), *oma* = kohteen on oltava kirjautuneen
käyttäjän (muuten 403, olematon kohde 404).

| Reitti | Metodi | Vaatimukset | Toiminta |
| --- | --- | --- | --- |
| `/` | GET | – | Etusivu: hakukenttä keskellä |
| `/search?query=`, `/search/<page>?query=` | GET | – | Kuvahaku, 20 sivulla. Tyhjä haku ohjaa `/`:hen. Jos tuloksia ei ole, näytetään etusivu ilmoituksella `No photos found` |
| `/latest`, `/latest/<page>` | GET | – | Uusimmat kuvat, 20 sivulla, ja `all tags` -valikko |
| `/collections`, `/collections/<page>` | GET | – | Uusimmat kokoelmat, 20 sivulla. `?query=` hakee kokoelmia |
| `/photo/<id>` | GET | – | Yhden kuvan näkymä. `?back=` kertoo, mihin back-painike palaa |
| `/image/<id>` | GET | – | Kuvadata (`image/jpeg`) |
| `/tag/<id>`, `/tag/<id>/<page>` | GET | – | Kuvat, joissa on tagi, 20 sivulla |
| `/collection/<id>` | GET | – | Kokoelman katselu |
| `/user/<id>`, `/user/<id>/<page>` | GET | – | Käyttäjäsivu: tilastot ja käyttäjän kuvat, 20 sivulla |
| `/user/<id>/collections`, `/user/<id>/collections/<page>` | GET | – | Käyttäjäsivu: tilastot ja käyttäjän kokoelmat, 20 sivulla |
| `/new_photo` | GET | login | Add-sivun `photos`-välilehti: kuvan lisäyslomake. Jos 500 kuvan raja on täynnä, lomakkeen tilalla on ilmoitus |
| `/create_photo` | POST | login, CSRF | Tallentaa kuvan ja ohjaa tagisivulle `/tags/<id>` |
| `/edit_photo/<id>` | GET | login, oma | Muokkausnäkymä |
| `/update_photo` | POST | login, CSRF, oma | Tallentaa kuvauksen, tiedot ja luokittelut |
| `/tags/<id>` | GET | login, oma | Kuvan tagit ja tagien sumea haku (`?query=`) |
| `/add_tag`, `/remove_tag` | POST | login, CSRF, oma | Lisää tai poistaa kuvan tagin |
| `/remove_photo/<id>` | GET / POST | login, oma (+ CSRF) | Vahvistussivu / poisto |
| `/create_comment` | POST | login, CSRF | Lisää kommentin kenen tahansa kuvaan |
| `/new_collection` | GET | login | Add-sivun `collections`-välilehti: aloittaa uuden kokoelman luonnoksen (tai jatkaa keskeneräistä) ja ohjaa `/collection_draft`:iin. Jos 50 kokoelman raja on täynnä, näytetään ilmoitus |
| `/edit_collection/<id>` | GET | login, oma | Lataa kokoelman luonnokseksi ja ohjaa `/collection_draft`:iin |
| `/collection_draft` | GET | login | Kokoelman luonti- ja muokkauslomake |
| `/update_collection_draft` | POST | login, CSRF | Lisää, poistaa tai siirtää luonnoksen kuvan, tallentaa kokoelman tai hylkää luonnoksen (`cancel`) |
| `/remove_collection/<id>` | GET / POST | login, oma (+ CSRF) | Vahvistussivu / poisto |
| `/register` | GET | – | Rekisteröintilomake |
| `/create` | POST | – | Luo käyttäjän, kirjaa sisään ja ohjaa `/`:hen |
| `/login` | GET / POST | – | Kirjautumislomake / kirjautuminen |
| `/logout` | GET | – | Kirjaa ulos ja ohjaa `/`:hen |
| `/theme/<theme>` | GET | – | Tallentaa teeman (`light` tai `dark`) evästeeseen ja palaa sivulle `?next=`. Tuntematon teema antaa 404 |

Sivutetuilla reiteillä liian pieni sivunumero ohjaa sivulle 1 ja liian suuri
viimeiselle sivulle. Kuva- ja kokoelmahaun hakusana säilyy ohjauksessa.

Reitit noudattavat kurssimateriaalin mallia: lomake näytetään GET-reitillä
(`/new_photo`), ja se lähetetään omaan POST-reittiin (`/create_photo`), joka ohjaa
lopuksi toiselle sivulle. Selaimen päivitys ei siis lähetä lomaketta
uudelleen.

## 7. Käyttäjät ja istunto

* **Käyttäjätunnus:** 1–30 merkkiä, ei pelkkiä välilyöntejä. Tunnus on uniikki
  (`UNIQUE`, isot ja pienet kirjaimet erotellaan). Varattu tunnus antaa
  ilmoituksen `Username already in use, pick another one`.
* **Salasana:** 10–30 merkkiä, ja se annetaan kahdesti. Tietokantaan
  tallennetaan vain hajautus (`generate_password_hash`).
* Onnistunut rekisteröinti kirjaa käyttäjän suoraan sisään ja ohjaa etusivulle.
* Virhetilanteessa (rekisteröinti tai kirjautuminen) lomake näytetään
  uudelleen ilmoituksen kanssa, ja kenttiin jäävät käyttäjän syöttämät arvot
  salasanat mukaan lukien. Arvot välitetään sivupohjalle parametrilla `filled`
  kurssimateriaalin tapaan, ja Jinja escapeaa ne.
* Kirjautumisvirheen ilmoitus (`Wrong username or password`) on sama väärälle
  tunnukselle ja väärälle salasanalle, joten tunnusten olemassaoloa ei voi
  päätellä.
* **Istunto** on Flaskin allekirjoitettu eväste. Siinä ovat `user_id`,
  `username` ja `csrf_token` sekä tarvittaessa kokoelman luonnos
  `collection_draft` (ks. luku 11). Kirjautuminen ja uloskirjautuminen
  poistavat luonnoksen, jotta se ei siirry toiselle käyttäjälle samassa
  selaimessa. Teema on omassa evästeessään `theme` eikä istunnossa, joten se
  säilyy uloskirjautumisen yli (ks. luku 13).
* **Pääsynhallinta:** `require_login()` vastaa kirjautumattomalle 403, kuten
  esimerkkisovelluksessa. Kirjautumista vaativia sivuja ei näytetä
  kirjautumattomalle yläpalkissa. Omistajuus tarkistetaan funktioilla
  `get_own_photo()` ja `get_own_collection()`: olematon kohde antaa 404 ja toisen
  käyttäjän kohde 403.
* **CSRF:** kirjautuminen luo satunnaisen tunnisteen
  (`secrets.token_hex(16)`), joka on piilokenttänä kaikissa kirjautuneen
  käyttäjän POST-lomakkeissa. `check_csrf()` tarkistaa sen. Kirjautumis- ja
  rekisteröintilomakkeissa tunnistetta ei ole, koska istuntoa ei vielä ole.
* **Uloskirjautuminen** on tavallinen linkki (`GET /logout`), kuten
  esimerkkisovelluksessa.

### Käyttäjäsivu (`/user/<id>`)

* Käyttäjäsivu näkyy kaikille ilman kirjautumista. Olematon käyttäjä antaa 404.
* Tilastot (`users.get_statistics`) haetaan yhdellä kyselyllä
  alikyselyinä: liittymispäivä (`users.date_time_added`), kuvien ja kokoelmien
  määrä, käyttäjän kuviin saatujen kommenttien määrä, käyttäjän kirjoittamien
  kommenttien määrä ja viimeisimmän kuvan päivämäärä.
* Luokittelujen jakauma (`users.get_class_counts`) lasketaan SQL:llä
  (`GROUP BY classes.id`), esim. `genre: landscape (5), street (2)`.
  Näytetään vain vaihtoehdot, joita käyttäjän kuvissa on.
* Sivun alaosassa ovat välilehdet `photos` ja `collections`, ja kumpikin
  lista on sivutettu kuten latest-näkymä.
* Käyttäjänimi on linkki käyttäjäsivulle kuvan tiedoissa (`by`), kommenteissa
  ja kokoelman sivun alareunassa. Latest-kokoelmien kortissa nimi on
  tavallista tekstiä, koska koko kortti on jo linkki kokoelmaan, eikä
  linkkejä voi sijoittaa sisäkkäin.
* Omalla käyttäjäsivulla tyhjän listan tekstissä on linkki add-sivulle
  (`Add a photo`, `Create a collection`).
* Kuvan poiston jälkeen palataan omalle käyttäjäsivulle ja kokoelman poiston
  jälkeen sen `collections`-välilehdelle.

### Add-sivu (`/new_photo`, `/new_collection`)

* Yläpalkin vasemman reunan `add` (`latest`-linkin oikealla puolella) avaa
  add-sivun, jossa on välilehdet `photos` (kuvan lisäyslomake) ja
  `collections` (uuden kokoelman lomake). Erillisiä my photos- ja my
  collections -sivuja ei ole, sillä oma käyttäjäsivu listaa omat kuvat ja
  kokoelmat.
* Välilehdet ovat yläpalkin keskellä (`layout.html`:n lohko `nav_center`)
  samankokoisella tekstillä kuin yläpalkin muut linkit; samoin latest-sivun
  välilehdet `photos` ja `collections`. Kapealla näytöllä välilehdet ovat
  yläpalkin muiden linkkien alla omalla rivillään. Kokoelmalomakkeen yläosa
  (otsikko, kuvaus ja painikkeet) on keskitetty samanlevyiseksi palstaksi
  (26 rem) kuin kuvan lisäyslomake, joten kummankin välilehden lomake alkaa
  samasta kohdasta. Kokoelman kuvat ja omien kuvien lista ovat sen alla
  leveämmässä palstassa (60 rem), jotta kuvat näkyvät riittävän suurina.
* Välilehdet ovat tavallisia reittejä eivätkä yksi `/add`-reitti, koska
  kokoelmalomake perustuu istunnossa olevaan luonnokseen (ks. luku 11).
  Olemassa olevan kokoelman muokkauksessa välilehtiä ei näytetä.
* Jos kuvien tai kokoelmien enimmäismäärä on täynnä, välilehdellä on lomakkeen
  sijaan ilmoitus (`add_limit.html`).

## 8. Kuvat

### Lisäys (`/new_photo` → `/create_photo`)

* Tiedoston on oltava `.jpg` tai `.jpeg` (pääte kirjainkoosta riippumatta) ja
  enintään 50 Mt, ja sen on alettava JPEG-tunnisteella `FF D8 FF`. Pelkkä pääte
  ei riitä, koska sen voi vaihtaa.
* Kuvaus on pakollinen, 1–200 merkkiä.
* Tagit annetaan valinnaisesti pilkuilla eroteltuina (enintään 20). Lisäyksen
  jälkeen avautuu tagisivu, jolla tageja voi hakea ja lisätä (ks. luku 9).
* Luokittelut valitaan valintaruuduista (ks. alla).
* Käyttäjällä voi olla enintään 500 kuvaa (`MAX_PHOTOS_PER_USER`).
* Virhetilanteessa palataan lomakkeeseen ilmoituksen kanssa. Selain ei voi
  täyttää tiedostokenttää uudelleen, joten kuva on valittava uudestaan.
  Tyhjä tai pelkistä välilyönneistä koostuva kuvaus antaa ilmoituksen
  `The description cannot be empty`, koska selaimen `required` päästää
  välilyönnit läpi. Liian pitkä kuvaus antaa 403, koska lomakkeen
  `maxlength` estää sen tavallisessa käytössä.

### Kuvan tiedot (`photos.parse_details`)

| Kenttä | Muoto | Näytetään |
| --- | --- | --- |
| camera | teksti, enintään 50 merkkiä | sellaisenaan |
| lens | teksti, enintään 50 merkkiä | sellaisenaan |
| focal length | luku 1.0–1000.0, enintään 1 desimaali | `50 mm` |
| aperture | luku 1.00–50.00, enintään 2 desimaalia | `f/2.8` |
| shutter speed | luku 0.01–5000.00, enintään 2 desimaalia | `1/250 s`, `2 s` |

* Kaikki kentät ovat valinnaisia. Tyhjä kenttä tallennetaan `NULL`-arvona, eikä
  sitä näytetä kuvan sivulla.
* Luvut tarkistetaan säännöllisellä lausekkeella `^[0-9]{1,4}(\.[0-9]{1,N})?$`
  ennen muunnosta. Näin `1e2`, `inf`, `nan`, negatiiviset luvut ja liian monet
  desimaalit hylätään, vaikka Pythonin `float()` hyväksyisi osan niistä.
  Desimaalipilkku hyväksytään pisteen lisäksi (`35,5`).
* Virheilmoitus nimeää kentän, esim. `Focal length must be a number between 1.0
  and 1000.0 with at most one decimal`.
* **Suljinaika** syötetään nimittäjänä, koska kamerat ilmoittavat lyhyet ajat
  muodossa 1/x: arvo `250` on 1/250 s. Arvot enintään 1 näytetään sekunteina
  (`0.5` → `2 s`). Suodatin `show_shutter_speed` muotoilee arvon, ja
  `show_number` poistaa turhat desimaalit (`50.0` → `50`).
* Tiedot näkyvät vain yhden kuvan näkymässä, eivät listauksissa.

### Luokittelut (`classes.py`)

| Luokittelu | Vaihtoehdot |
| --- | --- |
| genre | landscape, portrait, street, nature, wildlife, architecture, documentary, abstract, still life |
| medium | digital, film |
| color | color, black and white |

* Vaihtoehdot on määritelty tietokannassa (taulu `classes`, ks. luku 5), ja
  lomakkeet muodostetaan niistä: jokainen luokittelu on oma `fieldset`, jossa
  on valintaruutu jokaiselle vaihtoehdolle (`photo_classes_form.html`).
* Jokaisesta luokittelusta voi valita yhden tai useamman vaihtoehdon, tai ei
  yhtään, sillä luokittelut ovat valinnaisia.
* Lomake lähettää valitut `classes.id`-arvot kentässä `class_id`.
  `parse_class_ids()` hyväksyy vain taulussa olevat id:t ja poistaa
  toistot. Muu arvo antaa 403, koska siihen päätyy vain lomaketta muokkaamalla.
* Muokkaus korvaa kuvan kaikki luokittelut lomakkeen valinnoilla
  (`set_classes()`), joten valinnan poistaminen poistaa luokittelun.
* Kuvan sivulla luokittelut näkyvät tietojen joukossa (esim. `genre:
  landscape, nature`). Luokittelua, josta ei ole valittu mitään, ei näytetä.

### Yhden kuvan näkymä (`/photo/<id>`)

* Kuva on sivun keskellä, ja se on leveämpi kuin sen alla oleva sisältö:
  enintään 90 rem tai ikkunan levyinen sivun reunan välejä lukuun ottamatta.
  Kuvan alla on samanlevyinen tieto-osio: vasemmalla kuvaus ja oikealla
  `back` sekä omistajalle `edit` (samanlevyiset painikkeet), niiden alla
  kuvan tiedot, luokittelut, kuvaaja (`by`) ja lisäysaika ruudukkona, jossa
  nimi on arvon yläpuolella (`repeat(auto-fill, minmax(9rem, 1fr))`). Näin
  tiedot vievät vain pari riviä. Tietojen alla kapeammassa 65 rem:n
  palstassa ovat kommentit (ks. luku 10) ja niiden oikealla puolella tagit.
  Kapealla näytöllä kaikki on allekkain, ja tagit ovat ennen kommentteja.
* **Kuva koko ikkunan kokoisena:** kuvaa klikkaamalla se avautuu koko
  ikkunan kokoisena ja kokonaan näkyvissä (`object-fit: contain`), ja
  uudelleen klikkaamalla se sulkeutuu. Toteutus ei käytä JavaScriptiä: kuva on
  linkki osoitteeseen `#full`, ja CSS:n `:target` näyttää kiinteästi
  sijoitetun elementin `#full`, kun osoite päättyy siihen. Sulkeminen on linkki
  `#`, joten sivu palaa yläreunaan. Myös selaimen paluu sulkee kuvan. Esc ei
  sulje kuvaa, koska se vaatisi JavaScriptiä.
* **Back-painike:** listausten kuvalinkit vievät mukanaan oman osoitteensa
  (`?back=/latest/2`), joten back palaa samalle sivulle ja samaan hakuun.
  `get_back_url()` hyväksyy vain sovelluksen sisäiset polut: osoitteen on
  alettava `/`-merkillä, se ei saa alkaa `//` eikä sisältää `\`-merkkiä. Muuten
  palataan etusivulle. Tämä estää käyttämästä parametria ohjaukseen
  ulkopuoliselle sivulle (open redirect).

### Muokkaus ja poisto

* Muokkausnäkymässä kuva ja sen alla kommentit ovat vasemmalla, ja oikeassa
  17 rem:n palstassa ovat `back`, kuvan tiedot (`photo_info.html`), tagit
  (`photo_tags.html`) sekä lomake kuvaukselle, luokitteluille ja tiedoille ja
  painikkeet `edit tags` ja `delete photo`. Lomakkeet tarvitsevat oman
  palstansa, joten näkymä ei ole samanlainen kuin kuvan näkymä. Itse
  kuvatiedostoa ei voi vaihtaa.
* Poisto kysyy vahvistuksen omalla sivullaan. Jos kuva on jonkin kokoelman
  ainoa kuva, vahvistussivu luettelee kokoelmat, jotka poistuvat samalla.

## 9. Tagit (`tags.py`)

* **Normalisointi:** tagi muutetaan pieniksi kirjaimiksi, ja peräkkäiset
  välilyönnit yhdistetään. Sallittuja ovat kirjaimet (myös ääkköset), numerot,
  välilyönti ja yhdysmerkki, enintään 20 merkkiä. Näin `Lake`, `lake` ja
  ` LAKE ` ovat sama tagi.
* **Sama nimi, sama tagi:** `add_tag()` lisää tagin lauseella
  `INSERT OR IGNORE`, hakee sen `id`:n nimellä ja liittää sen kuvaan. Olemassa
  olevaa tagia ei siis luoda uudelleen.
* **Poisto:** kun tagi poistetaan kuvasta tai kuva poistetaan,
  `remove_unused_tags()` poistaa tagit, joita mikään kuva ei enää käytä.
* **Kaksivaiheinen lisäys:** lisäyslomakkeessa tagit kirjoitetaan
  pilkuilla eroteltuina, minkä jälkeen avautuu tagisivu `/tags/<id>`. Siellä
  hakukenttä (GET) näyttää olemassa olevia tageja painikkeina, ja
  painike `+ create #tagi` luo uuden. Ilman JavaScriptiä ehdotuksia ei voi
  näyttää kirjoittamisen aikana, joten haku tehdään lomakkeen lähetyksellä.
* **Sumea haku** (`find_tags`): jokaiselle tagille lasketaan samankaltaisuus.
  Alusta täsmäävä tagi saa arvon 1.0 ja tagi, jonka sisällä haku esiintyy,
  arvon 0.9. Muut tagit saavat `difflib.SequenceMatcher`in suhdeluvun (0–1), joka
  sietää kirjoitusvirheitä (`lnadscape` löytää tagin `landscape`). Arvoltaan
  vähintään 0.6 olevat tagit näytetään parhaasta alkaen, enintään 10.
  Vertailu tehdään Pythonissa kaikille tageille. Tagien määrä on pieni, ja
  SQLitessä ei ole valmista sumeaa hakua.
* Tagit ovat aina linkkejä sivulle `/tag/<id>`, jolla näkyvät kaikki tagin
  kuvat uusin ensin.
* **Kaikki tagit** (`get_all_tags`): uusimpien kuvien sivun `all tags`
  -valikko näyttää kaikki tagit ja niiden kuvien määrän yleisimmästä alkaen
  (samat määrät aakkosjärjestyksessä). Määrät lasketaan yhdellä kyselyllä
  (`GROUP BY tags.id`, `ORDER BY photo_count DESC, tags.title`), ja vain
  käytössä olevat tagit tulevat mukaan, koska käyttämättömät poistetaan.

## 10. Kommentit

* Kirjautunut käyttäjä voi kommentoida omia ja muiden kuvia. Kirjautumaton
  näkee kommentit ja painikkeen `log in to comment`.
* Kommentti on 1–200 merkkiä (alun ja lopun välilyönnit poistetaan). Tyhjä
  kommentti antaa ilmoituksen `The comment cannot be empty`, ja liian pitkä
  403, koska lomakkeen `maxlength` estää sen tavallisessa käytössä.
  Kuvassa voi olla enintään 100 kommenttia, minkä jälkeen lomake korvataan
  ilmoituksella.
* Kommentit näytetään kuvan ja sen tietojen alla lähetysjärjestyksessä
  kirjoittajan ja ajan kanssa. Otsikon `comments` ja ensimmäisen kommentin
  välissä ei ole viivaa, kommenttien välissä on. Rivinvaihdot säilyvät (`white-space: pre-line`), mutta HTML
  escapoidaan kuten kaikki käyttäjän syöte.
* Lähetyksen jälkeen palataan samaan näkymään kohtaan `#comments`: kuvan
  näkymässä `back`-osoite säilyy, ja muokkausnäkymästä lähetetty kommentti
  palaa muokkausnäkymään. Muokkausnäkymän osoite hyväksytään vain, jos se on
  täsmälleen saman kuvan `/edit_photo/<id>`.
* Kommentit poistetaan kuvan mukana.

## 11. Kokoelmat (`photo_collections.py`)

### Säännöt

* Otsikko 1–30 merkkiä (pakollinen), kuvaus enintään 200 merkkiä
  (valinnainen), 1–50 kuvaa. Käyttäjällä voi olla enintään 50 kokoelmaa.
* Kokoelmaan voi lisätä vain omia kuviaan. Tämä tarkistetaan kuvaa lisättäessä
  ja uudelleen tallennettaessa, koska kuva on voinut poistua sillä välin.
* Kansikuva on kokoelman ensimmäinen kuva (`position`-järjestyksessä). Se
  haetaan samassa kyselyssä alikyselynä (`cover_id`).

### Luonti ja muokkaus ilman JavaScriptiä

Ohjeen mukaan kuva siirtyy kokoelmaan `add`-painikkeella ja poistuu
listauksesta. Ilman JavaScriptiä jokainen painallus on lomakkeen lähetys, joten:

* **Koko sivu on yksi lomake** (`collection_form.html`). Kuvien
  lisäyspainikkeet (`<button name="add" value="<kuvan id>">`, plus-merkki) ja
  järjestyspainikkeet (`up`, `down`, `remove`) lähettävät myös otsikon ja
  kuvauksen, joten kirjoitettu teksti ei katoa. Lomakkeen ensimmäinen
  lähetyspainike on `create collection` / `save`, joten Enter tallentaa.
  Muissa painikkeissa on `formnovalidate`, joten kuvia voi lisätä ennen kuin
  pakollinen otsikko on täytetty.
* **Luonnos pidetään istunnossa** (`session["collection_draft"]`: kokoelman
  `id` tai `None`, otsikko, kuvaus ja kuvien `id`:t). Tietokantaan kirjoitetaan
  vasta tallennettaessa, joten sinne ei synny keskeneräisiä tai kuvattomia
  kokoelmia. Luonnos on pieni (enintään 50 numeroa ja kaksi lyhyttä tekstiä),
  joten se mahtuu evästeeseen.
* `/edit_collection/<id>` aloittaa aina uuden luonnoksen. `/new_collection`
  jatkaa keskeneräistä uutta kokoelmaa, jotta se ei katoa, kun add-sivun
  välilehteä vaihdetaan. Muokkausluonnos korvataan uudella.
* `cancel` on lomakkeen painike (`name="cancel"`, `formnovalidate`), joka
  hylkää luonnoksen ja palaa kokoelman sivulle tai uuden kokoelman kohdalla
  käyttäjäsivun `collections`-välilehdelle. Linkki ei riittäisi, koska
  luonnos on poistettava istunnosta.
* Lisäyksen, poiston ja siirron jälkeen ohjataan kohtaan `#selected`, jotta
  sivu ei hyppää alkuun.
* Muokkaus tallentaa otsikon ja kuvauksen ja kirjoittaa kokoelman kuvat
  uudelleen (`DELETE` + `INSERT` uusilla `position`-arvoilla).

### Poisto

* Kokoelman poisto kysyy vahvistuksen eikä poista kuvia.
* Jos kuvan poisto jättää kokoelman tyhjäksi,
  `remove_empty_collections()` poistaa kokoelman, koska kokoelmassa on oltava
  vähintään yksi kuva.

## 12. Selaus ja haku

* **Kuvahaku** (`/search`, `photos.find_photos`): `LIKE '%sana%'` kuvauksesta
  ja tagien nimistä, tulokset uusin ensin (`DISTINCT`, koska kuva voi osua
  usean tagin kautta). Tulokset sivutetaan, ja hakusana säilyy sivulinkeissä
  (`/search/2?query=…`). Osumien määrä lasketaan erikseen
  (`photos.find_count`, `COUNT(DISTINCT photos.id)`), jotta usean tagin kautta
  osuva kuva lasketaan kerran. SQLiten `LIKE` ei erottele
  kirjainkokoa vain kirjaimissa a–z, joten esim. `Ä` ja `ä` ovat eri merkit.
  Lisäksi `%` ja `_` toimivat hakusanassa jokerimerkkeinä.
* **Tagisivu** (`/tag/<id>`): tagin kuvat uusin ensin, sivutettuna kuten
  latest-näkymä.
* **Kokoelmahaku** (`/collections?query=`): sama `LIKE`-haku otsikosta ja
  kuvauksesta. Tulokset sivutetaan, ja hakusana säilyy sivulinkeissä
  (`/collections/2?query=…`).
* **Latest:** valinta `photos    collections` on yläpalkin keskellä, ja
  valitun alla on alaviiva (ks. luku 13). Molemmissa näkymissä on yläpalkin
  alla keskitetty hakukenttä (`.latest-top`): photos-näkymän kenttä hakee
  kuvia (`/search`), collections-näkymän kenttä kokoelmia.
* **All tags:** photos-näkymässä hakukentän oikealla puolella on
  pudotusvalikko `all tags`, joka avaa sen alle laatikon kaikista tageista
  (ks. luku 9). Valikko on HTML:n `<details>`/`<summary>`-elementti, joka
  avautuu ja sulkeutuu ilman JavaScriptiä. Painike näyttää samalta kuin
  bibtexgen-projektissa: teksti ja pieni nuoli, joka osoittaa ylös valikon
  ollessa auki. Laatikko on sivun päällä (`position: absolute`), joten sivu ei
  siirry, ja se vierittyy, jos tageja on paljon. Hakukenttä pysyy sivun
  keskellä, koska rivi on kolmipalstainen ruudukko (tyhjä, hakukenttä,
  valikko). Kapealla näytöllä valikko on hakukentän alla.
* **Sivutus** (`pagination.html`): `LIMIT`/`OFFSET`, 20 kohdetta sivulla
  (`PAGE_SIZE`), järjestys `date_time_added DESC, id DESC`. Toissijainen
  järjestys `id`:n mukaan pitää järjestyksen vakaana, kun kaksi kohdetta on
  lisätty samalla sekunnilla.

## 13. Käyttöliittymä

* **Yläpalkki** (`layout.html`, lohkot `nav_left`, `nav_center` ja `nav_right`): vasemmassa
  reunassa `exposure` (etusivulle), sen oikealla puolella `latest` ja
  kirjautuneelle sen oikealla puolella `add` (add-sivulle), ja oikealla kirjautuneelle oma
  käyttäjänimi (linkki omalle käyttäjäsivulle) ja `log out`, kirjautumattomalle `sign up`
  (rekisteröitymissivulle) ja `log in`. Oikean reunan viimeinen linkki on
  aina `log in` tai `log out`, joten se pysyy samassa kohdassa. Keskellä
  (`nav_center`) ovat latest- ja add-sivujen välilehdet `photos` ja
  `collections` samankokoisella tekstillä kuin yläpalkin muut linkit.
  Yläpalkki on kolmipalstainen ruudukko (`1fr auto 1fr`), joten välilehdet
  ovat aina sivun keskellä. Kapealla näytöllä linkit rivittyvät, käyttäjän
  linkit pysyvät oikeassa reunassa ja välilehdet ovat omalla rivillään.
  Kirjautumis- ja rekisteröintisivuilla on vain `exposure` ja `light / dark`.
* **Teema:** yläpalkin oikealla puolella, käyttäjänimen (tai `sign up`
  -linkin) vasemmalla puolella, ovat linkit `light / dark`, joista valittu on
  alleviivattu. Linkki (`/theme/<teema>?next=<sivu>`) tallentaa valinnan
  evästeeseen `theme` vuodeksi ja palaa samalle sivulle; `next` hyväksytään vain
  sovelluksen omana osoitteena (`get_back_url`). `layout.html` asettaa teeman
  `<html>`-elementin määreeseen `data-theme`, ja tumman teeman värit
  (`:root[data-theme="dark"]` tiedostossa `main.css`) korvaavat vaaleat
  CSS-muuttujat. Teema toimii ilman JavaScriptiä ja myös kirjautumattomalla.
* **Nykyinen sivu yläpalkissa:** sen osion linkki, jolla käyttäjä on, on
  alleviivattu kuten valittu välilehti: `latest` uusimpien kuvien ja
  kokoelmien sivuilla, `add` add-sivun välilehdillä (ei olemassa olevan
  kokoelman muokkauksessa) ja käyttäjänimi omalla käyttäjäsivulla. `layout.html`
  päättelee osion reitin nimestä (`request.endpoint`), ja linkki merkitään
  määreellä `aria-current="page"`, jonka myös ruudunlukijat tunnistavat.
* **Sivupohjat:** yhteiset osat ovat omia tiedostojaan, jotka liitetään
  `include`-lauseella: `photo_list.html` (kuvalista),
  `collection_list.html` (kokoelmaruudukko), `photo_info.html` (kuvan
  kuvaus ja tiedot), `photo_tags.html` (kuvan tagit),
  `photo_details_form.html` (kameratietojen kentät),
  `photo_classes_form.html` (luokittelujen valintaruudut), `comments.html`,
  `pagination.html`, `latest_tabs.html`, `add_tabs.html` sekä hakulomakkeet.
* **Kuvalistat:** kuvat ovat allekkain koko 60 rem:n palstan levyisinä.
  Yhden kuvan näkymä on kuvattu luvussa 8.
* **Kokoelmalistat:** kaksi saraketta, ja jos kokoelmia on vain yksi, se on
  keskellä. Kansikuvat rajataan suhteeseen 3:2 (`object-fit: cover`), jotta
  rivit ovat tasaisia. Kortissa on otsikko, kuvaus ja käyttäjäsivulla
  päiväys, latest-sivulla `by <username>`.
* **Plus-painikkeet:** kokoelmalomakkeen kuvan lisäyspainike on CSS:llä
  piirretty ohut plus-merkki (`::before`/`::after`, 2.8 rem). Omien kuvien
  listassa kuva on kolmipalstaisen ruudukon keskimmäisessä palstassa ja plus
  oikeanpuoleisessa. Vasen palsta on yhtä leveä mutta tyhjä, joten kuva on
  sivun keskellä. Plussan koko ja rako ovat `.collection-form`in
  CSS-muuttujia (`--plus-size`, `--pick-gap`), ja niistä laskettu
  `--pick-side` kaventaa `in this collection` -osion kuvien levyiseksi ja
  siirtää `your photos` -otsikon kuvien vasemman reunan tasalle. `your
  photos` -osion yläviiva piirretään `::before`-elementillä kuvien levyisenä,
  koska itse osion on oltava täysleveä plus-merkkien vuoksi.
* **Kokoelman sivu:** otsikko, kuvaus (enintään puoleen väliin kuvien
  leveydestä) ja omistajan `edit` ovat kuvien vasemman reunan tasalla, ja
  päiväys on viimeisen kuvan alla oikeassa reunassa.
* **Tyylit:** värit ja reunan väli (`--edge`) ovat CSS-muuttujia, joten tumma
  teema vaihtaa vain muuttujien arvot. Fonttina on
  Helvetica-tyyppinen järjestelmäfontti (`"Helvetica Neue", Helvetica, Arial`).
  Alle 700 px:n leveydellä palstat pinoutuvat allekkain ja reunan väli
  pienenee.
* **Virhesivut:** `@app.errorhandler(HTTPException)` näyttää kaikki
  HTTP-virheet (esim. 403, 404, 413) sivulla `error.html`, jossa on
  selitys ja linkki etusivulle. Kirjautumattomalle 403-sivu ehdottaa
  kirjautumista. Statuskoodi säilyy. Myös odottamaton poikkeus näkyy tällä
  sivulla (500), koska Flask muuttaa sen `InternalServerError`-virheeksi, joka
  on `HTTPException`. Flask kirjaa poikkeuksen lokiin, eikä sen sisältöä
  näytetä käyttäjälle. Debug-tilassa (`./run.sh --debug`) Flask näyttää
  sen sijaan oman virheenjäljityssivunsa.
* Käyttäjän syöte escapoidaan kaikkialla (Jinjan oletus). Rivinvaihdot
  näytetään CSS:llä eikä `<br>`-tageilla.

## 14. Testaus

Testit ovat `unittest`-testejä, jotka käyttävät Flaskin testiasiakasta.
`./test.sh` ajaa yksikkötestit, Robot-testit ja pylintin, ja se päättyy
virheeseen, jos jokin niistä epäonnistuu. `./test.sh unit`, `./test.sh robot`
ja `./test.sh lint` ajavat vain yhden osan ja `./test.sh tests.test_comments`
yhden testitiedoston. Jokainen osa asentaa virtuaaliympäristöön vain
tarvitsemansa työkalut, joten esim. `./test.sh unit` ei lataa Robot
Frameworkia eikä selainta. Osat vaativat eri Python-version: yksikkötestit
3.9, pylint 3.10 ja Robot-testit 3.11 (Browser-kirjasto).
Ilman skriptiä: `python3 -m unittest`.

| Tiedosto | Kattaa |
| --- | --- |
| `test_users.py` | Rekisteröinti ja sen virheet, syötteiden säilyminen virhetilanteissa, kirjautuminen, uloskirjautuminen, yläpalkin linkit ja niiden järjestys |
| `test_photos.py` | Kuvan lisäys (pääte, koko, JPEG-tunniste, kuvaus, 500 kuvan raja, oikea testikuva), kuvadatan palautus, näyttö, muokkaus, poisto, omistajuus, CSRF, latest-sivutus, add-sivun kuvarajan ilmoitus, back-painike ja sen osoitteen rajaus |
| `test_details.py` | Kameratietojen jäsennys ja rajat, virheilmoitukset, näyttömuotoilu (mm, f/, 1/x s), lisäys ja muokkaus, näkyvyys vain kuvan sivulla, kurssiohjeen testiarvot |
| `test_classes.py` | Luokittelut tietokannassa ja lomakkeissa, lisäys ja muokkaus, valinnaisuus, toistot, epäkelvot arvot, omistajuus, näyttö kuvan sivulla, poisto kuvan mukana |
| `test_tags.py` | Normalisointi, pilkkulista, sama nimi = sama tagi, sumea haku, lisäys ja poisto, 20 tagin raja, käyttämättömien tagien poisto, tagisivu ja sen sivutus, `all tags` -valikon järjestys ja linkit |
| `test_search.py` | Etusivun hakulomake, haku kuvauksesta ja tageista, usean tagin kautta osuva kuva näkyy kerran, haku ilman kirjautumista, tyhjä ja tulokseton haku, SQL-erikoismerkit hakusanassa, sivutus (sivujen sisältö, sivunumeron rajat, hakusanan säilyminen, kerran laskettava kuva, back-painike) |
| `test_comments.py` | Kommentointi omiin ja muiden kuviin, järjestys, pituus, 100 kommentin raja, kirjautumis- ja CSRF-vaatimus, escapointi, paluuosoitteet, poisto kuvan mukana |
| `test_security.py` | Materiaalin osan 8 tietoturvaongelmat: CSRF-token vaaditaan kaikilla POST-reiteillä (puuttuva, väärä ja toisen istunnon token) ja on jokaisessa POST-lomakkeessa, SQL-injektioyritykset hauissa, tallennettavissa teksteissä ja kirjautumisessa, XSS-yritykset kuvauksessa, kommentissa, käyttäjänimessä ja hakusanassa, ei `safe`-filtteriä sivupohjissa, kuvan `Content-Type` |
| `test_user_page.py` | Käyttäjäsivu: liittymispäivä, tilastot, luokittelujen jakauma, vain käyttäjän omat kohteet, sivutus, 404, linkit käyttäjäsivulle, escapointi |
| `test_add_page.py` | Add-sivu: yläpalkin `add`-linkki, välilehdet, kirjautumisvaatimus, poistetut my photos- ja my collections -sivut |
| `test_navigation.py` | Yläpalkin nykyisen sivun alleviivaus (latest, add, oma käyttäjäsivu, muut sivut) |
| `test_theme.py` | Oletusteema, teeman tallennus evästeeseen ja näkyminen kaikilla sivuilla, valitun teeman alleviivaus, tuntematon teema, paluuosoitteen rajaus |
| `test_errors.py` | Virhesivut (403 kirjautuneena ja ilman, 404, 405, 413, 500) |
| `test_collections.py` | Luonti, luonnos (lisäys, poisto, järjestys, tekstin säilyminen), validointi ja rajat, pääsynhallinta, muokkaus, poisto, tyhjäksi jäävän kokoelman poisto, katselu, keskeneräisen luonnoksen säilyminen ja hylkäys (`cancel`), kokoelmarajan ilmoitus, käyttäjäsivun kokoelmakortit, latest-kokoelmat, sivutus ja haku |

* `tests/base.py`:n `BaseTestCase` luo jokaiselle testille väliaikaisen
  tietokannan `schema.sql`:stä ja vaihtaa `config.database`n osoittamaan
  siihen, joten testit eivät koske kehitystietokantaan. Apumetodeja ovat mm.
  `register`, `login`, `logout`, `csrf_token`, `post` (lisää CSRF-tunnisteen),
  `upload_photo`, `add_photo`, `query` ja `execute`.
* Testikuvana käytetään sataa tavua, jotka alkavat JPEG-tunnisteella, koska
  sovellus tarkistaa vain tunnisteen. `test_upload_real_test_photos` lähettää
  lisäksi kansion `test_photos/` oikean kuvan ja tarkistaa, että sama data
  palautuu. Kansio ei ole versionhallinnassa, joten testi ohitetaan, jos kuvaa
  ei ole.
* Ulkoasua (sijainnit, koot) ei testata automaattisesti. Testit tarkistavat
  vain, että oikeat luokat ja elementit ovat sivulla. Ulkoasu on tarkistettu
  käsin kuvakaappauksista.

### Robot Framework (`story_tests/`)

Selaintestit käyttävät sovellusta oikealla selaimella (Chromium) kuten
käyttäjä: ne täyttävät lomakkeita, lähettävät kuvatiedoston ja klikkaavat
painikkeita. Rakenne on sama kuin bibtexgen-projektissa.

| Tiedosto | Kattaa |
| --- | --- |
| `resource.robot` | Yhteiset muuttujat ja avainsanat: selaimen avaus, tietokannan nollaus, rekisteröinti, kirjautuminen, kuvan lisäys |
| `login.robot` | Rekisteröinti, varattu tunnus, eri salasanat, siirtyminen rekisteröintisivulta kirjautumissivulle, väärä salasana (syötteet säilyvät kentissä), kirjautuminen ja uloskirjautuminen |
| `photos.robot` | Kuvan lisäys tietoineen ja tageineen, kuvauksen muokkaus, kuvan avaaminen koko ikkunan kokoiseksi ja sulkeminen, kuvan poisto, haku ja back-painike, haun sivutus ja paluu samalle sivulle, luokittelut, yläpalkin alleviivaus, `all tags` -valikko, teeman vaihto, käyttäjäsivu, add-sivun välilehdet |
| `comments.robot` | Toisen käyttäjän kuvan kommentointi, kirjautumattoman käyttäjän `log in to comment` |
| `collections.robot` | Kokoelman luonti add-sivulta plus-painikkeilla, keskeneräisen luonnoksen säilyminen välilehteä vaihdettaessa ja `cancel`, luonti ilman kuvia, järjestyksen ja otsikon muutos, näkyminen latest-sivulla ja haussa, kokoelman poisto |

* **Testipalvelin** `story_tests/server.py` käynnistää sovelluksen omalla
  tietokannallaan `robot_test.db`. Se lisää reitin `/reset_db`, joka luo
  tietokannan uudelleen ja tyhjentää istunnon. Jokainen testi alkaa sillä
  (`Reset Application`), joten testit eivät riipu toisistaan. Reittiä ei ole
  itse sovelluksessa, joten testien nollaustoiminto ei voi päätyä
  tuotantokäyttöön.
* **Testikuva** `story_tests/photo.jpg` on pieni, itse generoitu liukuväri
  (11 kt). Kansio `test_photos/` ei ole versionhallinnassa, joten CI
  tarvitsee oman kuvan.
* Ulkoasun sijainteja tarkistetaan elementtien rajauslaatikoilla
  (`Get BoundingBox`). Esimerkiksi kirjautumissivulla tarkistetaan, että
  `log in`- ja `register`-painikkeet ovat yhtä leveitä.
* Browser-kirjasto käyttää Node.js:ää. Paketti
  `robotframework-browser-batteries` tuo oman Node.js-ympäristönsä, joten
  testit eivät riipu koneelle asennetun Node.js:n versiosta.
* Paikallisesti testit ajetaan komennolla `./test.sh robot`. Skripti asentaa
  testiselaimen, käynnistää testipalvelimen taustalle portissa 5002, odottaa
  että se vastaa, ajaa testit ja pysäyttää palvelimen aina lopuksi, myös
  testien epäonnistuessa. Jos portti on jo käytössä, skripti pysähtyy
  virheilmoitukseen. Portin voi vaihtaa muuttujalla `PORT`. Portti on eri
  kuin `run.sh`:n 5001, joten testit voi ajaa sovelluksen ollessa käynnissä.
* Linuxilla Chromium voi tarvita järjestelmäkirjastoja. `WITH_DEPS=1
  ./test.sh robot` asentaa ne (`rfbrowser install --with-deps`, vaatii
  sudo-oikeudet). Jos Robot-testit epäonnistuvat Linuxilla ilman tätä,
  skripti neuvoo kokeilemaan sitä.

### Pylint

`pylint *.py tests story_tests` tarkistaa koodin tyylin (`pip install pylint`). Pylint on
vain kehitystyökalu, joten sovelluksen ainoa ajonaikainen riippuvuus on
edelleen Flask. `.pylintrc` pitää oletussäännöt käytössä ja poistaa niistä
vain ne, jotka kurssin esimerkkisovelluksen pylint-raportissa todetaan
tietoisiksi tyylivalinnoiksi:

| Poistettu sääntö | Peruste |
| --- | --- |
| `missing-*-docstring` | Docstring-kommentteja ei käytetä |
| `no-else-return` | `else`-haara `return`in jälkeen näyttää molemmat vaihtoehdot selvemmin |
| `inconsistent-return-statements` | GET/POST-reitit palauttavat arvon kummassakin haarassa, eikä Flask päästä muita metodeja funktioon asti |
| `dangerous-default-value` | Oletusarvoa `params=[]` ei muuteta funktiossa |
| vakioiden nimeäminen (`const-naming-style=any`) | `config.py`:n asetukset ovat pienillä kirjaimilla (`config.secret_key`) |

Lisäksi reittien sallittua haarojen, `return`-lauseiden ja parametrien määrää
on nostettu hieman (15, 8 ja 6), koska lomakereitit tarkistavat useita kenttiä.
Rivin enimmäispituus on oletuksen mukainen 100 merkkiä. Koodi saa nykyisillä
asetuksilla arvosanan 10/10. Juuren `pylint-report.md` näyttää Pylintin palautteen
oletusasetuksilla (`pylint --rcfile=/dev/null *.py`, 8.53/10) ja perustelee
jokaisen ilmoituksen.

### GitHub Actions

`.github/workflows/ci.yaml` ajetaan jokaisella pushilla (kaikki haarat) ja
pull requestilla. Työ asentaa Python 3.12:n ja ajaa samat skriptit kuin
paikallisesti: `./test.sh unit`, `WITH_DEPS=1 ./test.sh robot` ja
`./test.sh lint`. Jos jokin vaihe epäonnistuu, myöhempiä
vaiheita ei ajeta, ja ajo merkitään epäonnistuneeksi. Silloin Robotin
raportti (`log.html`, `report.html`, `output.xml`) ja palvelimen loki
tallennetaan artefaktiksi `robot-report`.

Kansio `test_photos/` ei ole versionhallinnassa, joten oikeaa kuvaa
käyttävä testi ohitetaan CI:ssä. Tietokanta luodaan testeissä aina
`schema.sql`:stä, eikä `database.db`:tä tarvita.

## 15. Päätökset

Keskeiset valinnat koottuna. Yksityiskohdat ovat viitatuissa luvuissa.

**Yleiset**

* Ei JavaScriptiä: kaikki vuorovaikutus on linkkejä ja lomakkeita (luvut 9 ja
  11). Pudotusvalikko on `<details>`-elementti (luku 12), koko ikkunan kuva
  CSS:n `:target` (luku 8) ja teeman vaihto linkki, joka asettaa evästeen
  (luku 13).
* Kuvat tallennetaan tietokantaan `BLOB`-sarakkeeseen eikä tiedostoina (luku 5).
* Poistot tehdään sovelluksessa käsin eikä `ON DELETE CASCADE` -määreillä,
  jotta käyttämättömät tagit ja tyhjät kokoelmat siivotaan samalla (luku 5).
* Kirjautumattomalle käyttäjälle kirjautumista vaativa sivu antaa 403 kuten
  esimerkkisovelluksessa, ja tällaiset linkit piilotetaan yläpalkista (luku 7).

**Kuvat ja tiedot**

* Kuvan JPEG-tunniste tarkistetaan päätteen lisäksi (luku 8).
* Suljinaika syötetään ja tallennetaan nimittäjänä 1/x (luku 8).
* Kuvan tiedot näytetään vain yhden kuvan näkymässä (luku 8).
* Luokittelujen vaihtoehdot ovat tietokannassa, ja käyttäjä valitsee niistä.
  Vapaat tagit täydentävät niitä (luvut 8 ja 9).

**Tagit ja kommentit**

* Tagit lisätään kahdessa vaiheessa: pilkkulista lisäyslomakkeessa ja sen
  jälkeen tagisivu, jolla on sumea haku (luku 9).
* Vain kirjautunut käyttäjä voi kommentoida (luku 10).

**Kokoelmat**

* Luonti ja muokkaus tehdään yhdellä lomakkeella, ja luonnos pidetään
  istunnossa, kunnes se tallennetaan (luku 11).
* Kuvien järjestystä voi muuttaa ↑/↓-painikkeilla (luku 11).
* Kokoelma, josta poistuu viimeinen kuva, poistetaan automaattisesti (luku 11).
* Kuvien väliin liitettäviä tekstiosuuksia, jotka olivat alkuperäisessä
  suunnitelmassa vielä epävarmoja, ei toteutettu. Sarake `position` tekee niiden lisäämisestä
  myöhemmin suoraviivaista.

**Ulkoasu**

* Fonttina on Helvetica-tyyppinen järjestelmäfontti (luku 13).
* Kuvien ja kokoelmien lisäys on yhdellä add-sivulla välilehtinä, ja oma
  käyttäjäsivu korvaa my photos- ja my collections -sivut (luku 7).
