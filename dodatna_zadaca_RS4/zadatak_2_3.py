import asyncio

import aiohttp

from klijent import posalji_zahtjev, prijava


async def dohvati_ocitanje(session, zaglavlja, kamera_id, scenarij):
    max_pokusaja = 3
    odgoda = 0.5

    for pokusaj in range(1, max_pokusaja + 1):
        print(f"{kamera_id}, pokušaj {pokusaj}/{max_pokusaja}")
        try:
            status, _, podaci = await asyncio.wait_for(
                posalji_zahtjev(session, zaglavlja, kamera_id, scenarij=scenarij, pokusaj=pokusaj),
                timeout=1,
            )
        except asyncio.TimeoutError:
            razlog = "istek vremena"
        else:
            print(f"  status {status}")
            if status == 200:
                return podaci
            if status != 503:
                return None
            razlog = "kamera nedostupna (503)"

        if pokusaj == max_pokusaja:
            print(f"  {razlog}, odustajemo")
            return None
        print(f"  {razlog}, čekam {odgoda} s")
        await asyncio.sleep(odgoda)
        odgoda *= 2


async def main():
    async with aiohttp.ClientSession() as session:
        zaglavlja = await prijava(session)
        print("--- PU-02, poteskoce ---")
        print(await dohvati_ocitanje(session, zaglavlja, "PU-02", "poteskoce"))
        print("--- RO-02, poteskoce, timeout 1 s ---")
        print(await dohvati_ocitanje(session, zaglavlja, "RO-02", "poteskoce"))


asyncio.run(main())
