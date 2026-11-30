import asyncio

import aiohttp


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get("https://catfact.ninja/fact") as response:
        response.raise_for_status()
        podaci = await response.json()
    print(f"Zahtjev {broj_zahtjeva}: odgovor primljen")
    return broj_zahtjeva, podaci["fact"], podaci["length"]


async def main():
    async with aiohttp.ClientSession() as klijent:
        zadaci = [dohvati_cinjenicu(klijent, i) for i in range(1, 6)]
        rezultati = await asyncio.gather(*zadaci)

    # najdulja činjenica prema duljini
    najdulja = max(rezultati, key=lambda rezultat: rezultat[2])
    broj_zahtjeva, tekst, duljina = najdulja
    print(f"Najdulja činjenica: {tekst}")
    print(f"Duljina: {duljina}")
    print(f"Dohvaćena zahtjevom broj: {broj_zahtjeva}")


asyncio.run(main())
