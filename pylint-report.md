# Pylint-raportti

Pylint antaa sovelluksen lopullisesta versiosta seuraavan raportin, kun se
ajetaan oletusasetuksilla (pylint 4.1.4):

```
$ pylint --rcfile=/dev/null *.py
************* Module app
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:27:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:31:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:37:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:43:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:50:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:58:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:66:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:70:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:73:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:92:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:98:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:103:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:112:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:116:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:120:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:126:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:131:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:154:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:169:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:194:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:215:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:235:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:244:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:265:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:277:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:295:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:295:0: R0912: Too many branches (15/12) (too-many-branches)
app.py:347:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:375:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:385:8: R1705: Unnecessary "else" after "return", remove the "else" and de-indent the code inside it (no-else-return)
app.py:375:0: R1710: Either all return statements in a function should return an expression, or none of them should. (inconsistent-return-statements)
app.py:397:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:414:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:427:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:437:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:447:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:447:0: R0911: Too many return statements (8/6) (too-many-return-statements)
app.py:498:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:511:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:539:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:570:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:591:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:614:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:625:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:636:8: R1705: Unnecessary "else" after "return", remove the "else" and de-indent the code inside it (no-else-return)
app.py:625:0: R1710: Either all return statements in a function should return an expression, or none of them should. (inconsistent-return-statements)
app.py:643:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:647:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:673:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:682:8: R1705: Unnecessary "else" after "return", remove the "else" and de-indent the code inside it (no-else-return)
app.py:673:0: R1710: Either all return statements in a function should return an expression, or none of them should. (inconsistent-return-statements)
app.py:691:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module classes
classes.py:1:0: C0114: Missing module docstring (missing-module-docstring)
classes.py:3:0: C0116: Missing function or method docstring (missing-function-docstring)
classes.py:12:0: C0116: Missing function or method docstring (missing-function-docstring)
classes.py:25:0: C0116: Missing function or method docstring (missing-function-docstring)
classes.py:29:0: C0116: Missing function or method docstring (missing-function-docstring)
classes.py:45:0: C0116: Missing function or method docstring (missing-function-docstring)
classes.py:51:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module config
config.py:1:0: C0114: Missing module docstring (missing-module-docstring)
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
config.py:2:0: C0103: Constant name "database" doesn't conform to UPPER_CASE naming style (invalid-name)
************* Module db
db.py:1:0: C0114: Missing module docstring (missing-module-docstring)
db.py:6:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:12:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:12:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
db.py:19:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:22:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:22:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
************* Module photo_collections
photo_collections.py:1:0: C0114: Missing module docstring (missing-module-docstring)
photo_collections.py:18:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:26:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:32:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:39:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:45:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:50:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:63:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:71:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:74:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:83:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:87:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:97:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:101:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:112:0: C0116: Missing function or method docstring (missing-function-docstring)
photo_collections.py:119:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module photos
photos.py:1:0: C0114: Missing module docstring (missing-module-docstring)
photos.py:11:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:17:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:28:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:55:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:55:0: R0913: Too many arguments (6/5) (too-many-arguments)
photos.py:55:0: R0917: Too many positional arguments (6/5) (too-many-positional-arguments)
photos.py:71:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:88:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:93:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:97:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:106:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:110:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:117:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:127:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:139:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:144:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:152:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:156:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:169:0: C0116: Missing function or method docstring (missing-function-docstring)
photos.py:177:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module seed
seed.py:1:0: C0114: Missing module docstring (missing-module-docstring)
seed.py:47:0: C0116: Missing function or method docstring (missing-function-docstring)
seed.py:51:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module tags
tags.py:1:0: C0114: Missing module docstring (missing-module-docstring)
tags.py:9:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:18:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:30:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:35:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:43:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:51:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:55:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:66:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:76:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:81:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:86:0: C0116: Missing function or method docstring (missing-function-docstring)
tags.py:93:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module users
users.py:1:0: C0114: Missing module docstring (missing-module-docstring)
users.py:5:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:17:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:31:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:46:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:54:4: R1705: Unnecessary "else" after "return", remove the "else" and de-indent the code inside it (no-else-return)

------------------------------------------------------------------
Your code has been rated at 8.53/10
```

Raportti kattaa sovelluksen Python-tiedostot ja skriptin `seed.py`. Ilman
valitsinta `--rcfile=/dev/null` Pylint käyttää projektin asetustiedostoa
`.pylintrc`. Se poistaa käytöstä alla perustellut ilmoitukset, joten komento
`pylint *.py tests story_tests` ei anna yhtään ilmoitusta (10.00/10). Tämä
tarkistus ajetaan myös GitHub Actionsissa jokaisen pushin yhteydessä
(`./test.sh lint`).

Käydään seuraavaksi läpi raportin ilmoitukset ja perustellaan, miksi niitä ei
ole korjattu sovelluksessa.

## Docstring-ilmoitukset

Suurin osa ilmoituksista (115 kpl) on seuraavan tyyppisiä:

```
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:27:0: C0116: Missing function or method docstring (missing-function-docstring)
```

Ilmoitukset tarkoittavat, että moduuleissa ja funktioissa ei ole
docstring-kommentteja. Sovelluksen kehityksessä on tehty tietoinen päätös
olla käyttämättä docstring-kommentteja, kuten kurssin esimerkkisovelluksessa.
Funktiot ovat lyhyitä, ja niiden nimet kertovat, mitä ne tekevät (esim.
`get_user_photos_page`, `collection_limit_reached`). Kommentteja on käytetty
niissä kohdissa, joissa toiminta ei ole ilmeistä, ja sovelluksen rakenne on
kuvattu tarkemmin [arkkitehtuurikuvauksessa](docs/arkkitehtuurikuvaus/README.md).

## Tarpeeton else

Raportissa on neljä seuraavanlaista ilmoitusta:

```
app.py:385:8: R1705: Unnecessary "else" after "return", remove the "else" and de-indent the code inside it (no-else-return)
```

Esimerkiksi kirjautumisen tarkistus `users.check_login` on seuraava:

```python
if check_password_hash(password_hash, password):
    return user_id
else:
    return None
```

Ilmoituksen mukaan `else`-haaran voisi poistaa, koska `if`-haara päättyy
`return`-käskyyn. Koodi toimisi samoin myös ilman sitä. Tässä sovelluksessa
`else`-haara on kuitenkin pidetty tarkoituksella, koska se tuo selkeästi esille,
että funktiolla on kaksi vaihtoehtoista lopputulosta. Muut ilmoitukset koskevat
reittejä `remove_collection`, `remove_photo` ja `login`, joissa lomakkeen
painike tai kirjautumisen onnistuminen valitsee kahdesta ohjauksesta.

## Puuttuva palautusarvo

Raportissa on kolme seuraavanlaista ilmoitusta:

```
app.py:375:0: R1710: Either all return statements in a function should return an expression, or none of them should. (inconsistent-return-statements)
```

Ilmoitukset koskevat reittejä `remove_collection`, `remove_photo` ja `login`,
jotka käsittelevät sekä GET- että POST-pyynnöt. Esimerkiksi:

```python
@app.route("/remove_photo/<int:photo_id>", methods=["GET", "POST"])
def remove_photo(photo_id):
    ...
    if request.method == "GET":
        return render_template("remove_photo.html", ...)

    if request.method == "POST":
        ...
```

Pylintin mielestä funktion lopussa pitäisi olla `return`, koska
`request.method` voisi periaatteessa olla jokin muu kuin `GET` tai `POST`.
Reitin määrittely `methods=["GET", "POST"]` kuitenkin takaa, että Flask
hylkää muut metodit (405) jo ennen funktion kutsumista, joten tilannetta ei
voi syntyä. Molemmat ehdot on kirjoitettu näkyviin, jotta koodista näkee
suoraan, kumpaa pyyntöä kukin osa käsittelee. Sama tapa on käytössä kurssin
esimerkkisovelluksessa.

## Vaarallinen oletusarvo

Raportissa on kaksi seuraavaa ilmoitusta:

```
db.py:12:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
db.py:22:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
```

Nämä ilmoitukset liittyvät tietokantafunktioihin `execute` ja `query`:

```python
def execute(sql, params=[]):
def query(sql, params=[]):
```

Tyhjä lista oletusarvona voi olla vaarallinen, koska Python luo listan vain
kerran, ja jos funktio muuttaisi listaa, muutos näkyisi seuraavissa
kutsuissa. Tässä sovelluksessa funktiot välittävät listan vain SQLitelle eivätkä
koskaan muuta sitä, joten ongelmaa ei synny. Tapa on sama kuin kurssin
esimerkkisovelluksessa.

## Vakion nimi

Raportissa on kaksi seuraavaa ilmoitusta:

```
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
config.py:2:0: C0103: Constant name "database" doesn't conform to UPPER_CASE naming style (invalid-name)
```

Pylintin mukaan moduulin tasolla määritellyt muuttujat ovat vakioita, ja ne
tulisi kirjoittaa isoilla kirjaimilla. Tiedoston `config.py` asetukset on
kuitenkin kirjoitettu pienillä kirjaimilla kurssin esimerkkisovelluksen
tapaan (`app.secret_key = config.secret_key`). Lisäksi `config.database` ei
ole varsinainen vakio, koska testit vaihtavat sen osoittamaan omaan
väliaikaiseen tietokantaansa.

## Liian monta haaraa tai return-käskyä

Raportissa on seuraavat kaksi ilmoitusta:

```
app.py:295:0: R0912: Too many branches (15/12) (too-many-branches)
app.py:447:0: R0911: Too many return statements (8/6) (too-many-return-statements)
```

Ensimmäinen ilmoitus koskee reittiä `update_collection_draft`, joka käsittelee
kokoelmalomakkeen kaikki painikkeet: kuvan lisäys, poisto ja siirto ylös tai
alas, tallennus ja peruutus. Ilman JavaScriptiä jokainen painike lähettää koko
lomakkeen samaan reittiin, joten reitissä on haara jokaiselle painikkeelle.
Tallennus on jo erotettu omaksi funktiokseen (`save_collection_draft`).

Toinen ilmoitus koskee reittiä `create_photo`, joka tarkistaa kuvan
lisäyslomakkeen kentät: kuvauksen, kuvan tiedot, luokittelut, tägit, tiedoston
päätteen, koon ja JPEG-tunnisteen. Jokaisesta virheestä palataan lomakkeelle
omalla ilmoituksella, ja jokainen paluu on oma `return`-käskynsä.

Reitit voisi jakaa pienempiin funktioihin, mutta silloin yhden lomakkeen
käsittely hajaantuisi useaan paikkaan. Nyt kaikki tarkistukset ovat yhdessä
paikassa siinä järjestyksessä, jossa ne tehdään, mikä helpottaa koodin
lukemista. Projektin `.pylintrc` nostaa siksi rajoja hieman (15 haaraa, 8
return-käskyä).

## Liian monta parametria

Raportissa on seuraavat kaksi ilmoitusta samasta funktiosta:

```
photos.py:55:0: R0913: Too many arguments (6/5) (too-many-arguments)
photos.py:55:0: R0917: Too many positional arguments (6/5) (too-many-positional-arguments)
```

Funktio `add_photo(user_id, image, description, details, tag_titles,
class_ids)` lisää kuvan ja kaikki siihen kerralla liittyvät tiedot. Kuvan
tiedot (kamera, objektiivi ja asetukset) on jo koottu yhdeksi sanakirjaksi
`details`. Loput parametrit ovat erillisiä asioita, ja niiden kokoaminen
esimerkiksi yhdeksi sanakirjaksi vain piilottaisi, mitä funktio tarvitsee.
Projektin `.pylintrc` sallii siksi kuusi parametria.
