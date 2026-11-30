import asyncio

import aiohttp


async def dohvati_cinjenicu(klijent, broj_zahtjeva, pokusaj):
    # stvarni dohvat, vraća HTTP status i činjenicu (None ako status nije 200)
    async with klijent.get("https://catfact.ninja/fact") as response:
        if response.status != 200:
            return response.status, None
        podaci = await response.json()
        return 200, podaci["fact"]


async def simuliraj_dohvat(klijent, broj_zahtjeva, pokusaj):
    # simulacija koja zamjenjuje samo dohvat
    if broj_zahtjeva == 2 and pokusaj == 1:
        await asyncio.sleep(3)  # dulje od vremenskog ograničenja od 2 s
    elif broj_zahtjeva == 5:
        await asyncio.sleep(0.1)
        return 503, None
    else:
        await asyncio.sleep(0.1)
    return 200, f"Činjenica broj {broj_zahtjeva}"


async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor, simulacija):
    dohvat = simuliraj_dohvat if simulacija else dohvati_cinjenicu
    max_pokusaja = 3
    odgoda = 0.5

    for pokusaj in range(1, max_pokusaja + 1):
        # svaki pokušaj mora dobiti mjesto na semaforu
        async with semafor:
            try:
                status, cinjenica = await asyncio.wait_for(
                    dohvat(klijent, broj_zahtjeva, pokusaj), timeout=2
                )
            except asyncio.TimeoutError:
                razlog = "istek vremena"
            else:
                if status == 200:
                    return broj_zahtjeva, pokusaj, cinjenica, None
                if status != 503:
                    return broj_zahtjeva, pokusaj, None, f"HTTP status {status}"
                razlog = "status 503"

        # semafor je ovdje oslobođen, pa drugi zahtjevi mogu krenuti dok čekamo
        if pokusaj == max_pokusaja:
            return broj_zahtjeva, pokusaj, None, razlog
        await asyncio.sleep(odgoda)
        odgoda *= 2


async def pokreni(simulacija):
    semafor = asyncio.Semaphore(3)
    async with aiohttp.ClientSession() as klijent:
        zadaci = [
            dohvati_s_ponavljanjem(klijent, i, semafor, simulacija)
            for i in range(1, 9)
        ]
        rezultati = await asyncio.gather(*zadaci)

    dohvaceno = 0
    neuspjesno = 0
    ukupno_pokusaja = 0
    for broj_zahtjeva, pokusaji, cinjenica, razlog in rezultati:
        ukupno_pokusaja += pokusaji
        if cinjenica is not None:
            dohvaceno += 1
            print(f"Zahtjev {broj_zahtjeva} ({pokusaji}. pokušaj): {cinjenica}")
        else:
            neuspjesno += 1
            print(f"Zahtjev {broj_zahtjeva} ({pokusaji}. pokušaj): neuspjeh ({razlog})")

    print(f"Dohvaćeno: {dohvaceno}")
    print(f"Neuspješnih zahtjeva: {neuspjesno}")
    print(f"Ukupno pokušaja: {ukupno_pokusaja}")


async def main():
    print("--- Simulacija ---")
    await pokreni(simulacija=True)
    print("--- Stvarni API ---")
    await pokreni(simulacija=False)


asyncio.run(main())
