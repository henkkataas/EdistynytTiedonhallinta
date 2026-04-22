Kuvankaappaus MySQL Workbench
<img width="260" height="477" alt="Näyttökuva 2026-04-22 135506" src="https://github.com/user-attachments/assets/98c7ec00-3d27-4df9-9125-fb1b12de0550" />

Tietokanta luotu edistynyt tiedonhallintakurssille käyttäen OpenAQ:ta ja OpenStreetMapia. Tekoälyä konsultoitu koodin virheiden kanssa, unit -> monikkoon units ja VARCHAR -> DATETIME, jotta tiedonhaku onnistuu S3:sta tietokantaan ja miten ajaa MySQL tietokanta dockerissa.

Tämä osa projektia vastaa ilmanlaadun historiadatan noutamisesta, esikäsittelystä ja tallentamisesta MySQL-tietokantaan.

## Tekniset ratkaisut

### 1. Datan haku ja käsittely
- Lähde: Data noudetaan Amazon S3 -arkistosta (openaq-data-archive), mikä mahdollistaa suurten historiadatojen käsittelyn ilman reaaliaikaisen rajapinnan rajoituksia.
- Esikäsittely: Käytetty Pandas-kirjastoa datan siivoamiseen. Aikaleimat muunnetaan automaattisesti Pythonin datetime-olioiksi ennen tallennusta, mikä varmistaa datan eheyden.

### 2. Tietokantaoptimointi
- Tietotyypit: timestamp-sarake on muutettu VARCHAR-muodosta DATETIME-muotoon. Tämä mahdollistaa nopeammat aikavälihaut ja pienemmän tallennustilan.
- Indeksointi: Tietokantaan on luotu indeksit idx_location_timestamp ja idx_parameter. Tämä parantaa hakuja, kun datamäärä kasvaa tuhansiin riveihin.
- Infrastruktuuri: Tietokantaympäristö on toteutettu Dockerilla, mikä takaa ympäristön riippumattomuuden ja helpon toistettavuuden.

### 3. Tietoturva
- Ympäristömuuttujat: API-avaimet ja tietokannan kirjautumistiedot on suojattu .env-tiedostolla.
- SQL-injektiot: Kaikki tietokantakirjoitukset on toteutettu parametrisoiduilla kyselyillä %s.

## Asennus
1. Asenna riippuvuudet: ``pip install -r requirements.txt``
2. Määritä tietokantatiedot .env-tiedostoon.
3. Aja datan haku: ``python fetch_measurments.py``
