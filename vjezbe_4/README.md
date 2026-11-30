# Vježbe 4 – konkurentna obrada HTTP zahtjeva (aiohttp, timeout, Semaphore, retry/backoff)

Rješenja zadataka za vježbu iz skripte RS4. Zadaci 2 i 6 koriste biblioteku `aiohttp`, ostali samo `asyncio` i `time`.

| Zadatak | Datoteka | Što radi |
|---|---|---|
| 5.1 | `zadatak_1.py` | tri kamere, sekvencijalno i s `gather()`, mjerenje vremena |
| 5.2 | `zadatak_2.py` | pet konkurentnih dohvata s `catfact.ninja`, najdulja činjenica |
| 5.3 | `zadatak_3.py` | `wait_for()` po kameri, `TimeoutError` i `ConnectionError`, prosjek |
| 5.4 | `zadatak_4.py` | `Semaphore(3)` i `Semaphore(4)`, brojač aktivnih zahtjeva |
| 5.5 | `zadatak_5.py` | tri pokušaja, odgoda 0,5 s pa 1 s |
| 5.6 | `zadatak_6.py` | semafor + timeout + retry/backoff, simulacija i stvarni API |

## Pokretanje

```bash
pip install -r requirements.txt   # samo za zadatke 2 i 6
python3 zadatak_1.py
```

## Odgovori na pitanja

**5.1.** Sekvencijalno se trajanja zbrajaju: 3 + 1 + 2 = 6 s. Konkurentno sve kamere čekaju istodobno, pa je trajanje jednako najduljem čekanju, tj. 3 s. Odgovori stižu redoslijedom 2, 3, 1 (prema trajanju), a `gather()` vraća rezultate redoslijedom kojim smo mu predali korutine, pa je lista `[1, 2, 3]`. Redoslijed rezultata ne ovisi o tome koji je zahtjev prvi završio.

**5.3.** Ako sve četiri kamere zakasne, nema nijednog uspješnog očitanja pa se prosjek ne može izračunati. Program to provjeri i ispiše da nijedna kamera nije vratila brzinu, umjesto da dijeli s nulom.

**5.4.** Zahtjevi se obrađuju u skupinama ("valovima") od najviše onoliko zahtjeva koliko dopušta semafor. Ukupno trajanje je broj valova puta trajanje jedne obrade: ceil(8 / ograničenje) · 1 s. Za ograničenje 3 to je ceil(8/3) = 3 s, a za 4 je ceil(8/4) = 2 s. Izmjereno: 3,00 s i 2,00 s, a najveći broj aktivnih zahtjeva bio je 3, odnosno 4.

`ceil` zaokružuje broj prema gore na prvi cijeli broj, npr. ceil(2,67) = 3. Zaokružujemo prema gore jer zadnji val ne mora biti pun, ali svejedno traje cijelu sekundu. Kod ograničenja 3 zahtjevi se obrađuju u skupinama 3 + 3 + 2. Zahtjevi 7 i 8 u zadnjem valu spavaju punu 1 s, pa je to treći val, a ne "2,67 vala". Bez zaokruživanja bismo dobili 2,67 s, što je krivo. Kod ograničenja 4 dijeljenje 8 / 4 = 2 ide bez ostatka, pa zaokruživanje ništa ne mijenja.

**5.5.** Kad treći pokušaj istekne, klijent je poslao 3 zahtjeva i čekao je 2 puta (0,5 s i 1 s). Nakon trećeg isteka ne čeka, nego odmah javlja neuspjeh.

**5.6.** Simulacija daje 7 dohvaćenih činjenica, 1 neuspješan zahtjev (5) i 11 pokušaja ukupno (zahtjev 2 treba 2 pokušaja, zahtjev 5 treba 3, ostalih šest po 1).
