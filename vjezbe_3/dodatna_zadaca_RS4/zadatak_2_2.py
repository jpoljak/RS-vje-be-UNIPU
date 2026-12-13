import asyncio

import aiohttp

from klijent import posalji_zahtjev, prijava


async def dohvati_ocitanje(session, zaglavlja, kamera_id, scenarij):
    max_pokusaja = 3

    for pokusaj in range(1, max_pokusaja + 1):
        try:
            status, _, podaci = await asyncio.wait_for(
                posalji_zahtjev(session, zaglavlja, kamera_id, scenarij=scenarij, pokusaj=pokusaj),
                timeout=1,
            )
        except asyncio.TimeoutError:
            print(f"{kamera_id}, pokušaj {pokusaj}: istek vremena")
            continue

        print(f"{kamera_id}, pokušaj {pokusaj}: status {status}")
        if status == 200:
            return podaci
        if status != 503:
            return None

    return None


async def main():
    async with aiohttp.ClientSession() as session:
        zaglavlja = await prijava(session)
        podaci = await dohvati_ocitanje(session, zaglavlja, "PU-02", "poteskoce")
        print(f"Očitanje: {podaci}")


asyncio.run(main())
