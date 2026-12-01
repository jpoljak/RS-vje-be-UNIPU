# Dodatna zadaća RS4 – konkurentna obrada zahtjeva prema poslužitelju "Kamere" (izvanredni)

Rok: 13. 12. 2026. u 18:00. Zadatak je rađen samostalno.

Poslužitelj: https://fipubot.unipu.hr/rs3 (Swagger: https://fipubot.unipu.hr/rs3/docs)

## Pokretanje

```bash
pip install aiohttp
export RS_EMAIL=ime.prezime@unipu.hr
read -s RS_LOZINKA; export RS_LOZINKA

python3 zadatak_0.py
python3 zadatak_1.py
python3 zadatak_2_1.py
python3 zadatak_2_2.py
python3 zadatak_2_3.py
python3 zadatak_2_4.py   # šalje 160 zahtjeva, pokrenuti samo jednom
python3 zadatak_2_5.py   # šalje 160 zahtjeva, pokrenuti samo jednom
python3 zadatak_3.py     # pokrenuti zajedno s drugim studentima
```

Email i lozinka čitaju se iz varijabli okruženja, a zajednički dio klijenta (`BASE_URL`, prijava, slanje zahtjeva) nalazi se u `klijent.py`.

| Zadatak | Datoteka |
|---|---|
| 0 | `zadatak_0.py` |
| 1 | `zadatak_1.py` |
| 2.1 | `zadatak_2_1.py` |
| 2.2 | `zadatak_2_2.py` |
| 2.3 | `zadatak_2_3.py` |
| 2.4 | `zadatak_2_4.py` |
| 2.5 | `zadatak_2_5.py` |
| 3 | `zadatak_3.py` |

## Zadatak 0 – pristup poslužitelju

**Rute iz Swagger dokumentacije:**

| Metoda | Putanja |
|---|---|
| POST | `/auth/register` |
| POST | `/auth/login` |
| GET | `/kamere` |
| GET | `/kamere/{kamera_id}/ocitanje` |
| GET | `/health` |

**curl naredbe** (lozinka i token dolaze iz varijabli):

```bash
TOKEN=$(curl -s -X POST https://fipubot.unipu.hr/rs3/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"unipu_email\": \"$RS_EMAIL\", \"lozinka\": \"$RS_LOZINKA\"}" \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

curl -s https://fipubot.unipu.hr/rs3/kamere -H "Authorization: Bearer $TOKEN"
```

**Ispis `zadatak_0.py`:**

```
GET /health: status 200, odgovor {'status': 'ok, živ sam i zdrav!'}
Prijava uspjela.
PU-01: Pula, ulaz sjever
PU-02: Pula, ulaz jug
RO-01: Rovinj, ulaz sjever
RO-02: Rovinj, ulaz jug
PO-01: Poreč, ulaz sjever
PO-02: Poreč, ulaz jug
```

## Zadatak 1 – sekvencijalni i konkurentni dohvat

| Način dohvata | Izmjereno trajanje (s) | Broj uspješnih očitanja |
|---|---:|---:|
| Sekvencijalno | 2,13 | 6/6 |
| Konkurentno, najviše 2 aktivna zahtjeva | 1,02 | 6/6 |
| Konkurentno, najviše 6 aktivnih zahtjeva | 0,36 | 6/6 |

Jedno očitanje traje oko 0,3 s. Sekvencijalno se trajanja zbrajaju (6 · 0,3 s), uz ograničenje 2 zahtjevi idu u tri skupine po dva, a uz ograničenje 6 svi čekaju istodobno pa je trajanje otprilike jedno očitanje. Prvo mjerenje (sekvencijalno) uključuje i uspostavu veze s poslužiteljem, pa je malo dulje od očekivanih 6 · 0,3 s.

## Zadatak 2 – testiranje konkurentnosti

**2.1. Scenariji na kameri PU-02**

| Zahtjev | HTTP status |
|---|---:|
| `scenarij=normalno` | 200 |
| `scenarij=poteskoce`, `pokusaj=1` | 503 |
| `scenarij=poteskoce`, `pokusaj=2` | 200 |

**2.2. Ponovni pokušaj.** Klijent do tri puta šalje zahtjev i na `503` ili istek vremena povećava `pokusaj`. Za PU-02 u scenariju `poteskoce` dobije očitanje u drugom pokušaju:

```
PU-02, pokušaj 1: status 503
PU-02, pokušaj 2: status 200
```

**2.3. Eksponencijalni backoff** (0,5 s pa 1 s). Za RO-02 u scenariju `poteskoce` s timeoutom od 1 s svi pokušaji isteknu (kamera odgovara tek nakon 3 s), pa klijent nakon trećeg pokušaja odustaje:

```
RO-02, pokušaj 1/3
  istek vremena, čekam 0.5 s
RO-02, pokušaj 2/3
  istek vremena, čekam 1.0 s
RO-02, pokušaj 3/3
  istek vremena, odustajemo
```

Za PU-02 klijent nakon `503` čeka 0,5 s i u drugom pokušaju dobiva očitanje.

**2.4. 160 konkurentnih zahtjeva** (bez semafora, `TCPConnector(limit=160)`):

| Prvi pokušaji | Broj |
|---|---:|
| Status 200 | 123 |
| Status 429 | 37 |
| Ostalo | 0 |

Zaglavlje `Retry-After` u odgovoru `429` imalo je vrijednost **30** (sekundi).

**2.5. Čekanje prema `Retry-After`.** Isti pokus, ali klijent nakon `429` čeka onoliko sekundi koliko piše u zaglavlju i ponavlja samo taj zahtjev (najviše tri pokušaja):

| Ishod | Broj |
|---|---:|
| Prvi pokušaj 200 | 125 |
| Prvi pokušaj 429 | 35 |
| Od odbijenih naknadno uspjelo | 35 |
| Od odbijenih neuspješno nakon tri pokušaja | 0 |

Brojke se između pokusa razlikuju (123 / 37 u 2.4 i 125 / 35 u 2.5), jer na javnom poslužitelju broj zahtjeva koji se vremenski preklapaju ovisi o mreži.

## Zadatak 3 – istodobna očitanja različitih studenata

Skripta `zadatak_3.py` šalje jedan zahtjev za RO-02 (`scenarij=poteskoce`, timeout 5 s) i ispisuje status, `Retry-After` i odgovor poslužitelja (polje `detail` kod `429`).

Pokus s drugim studentima još nije izveden, pa odgovor na pitanje "Koliko zahtjeva od različitih studenata može istovremeno obrađivati poslužitelj?" nije upisan.
