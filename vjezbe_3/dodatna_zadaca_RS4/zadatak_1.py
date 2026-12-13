import asyncio
import time

import aiohttp

from klijent import BASE_URL, posalji_zahtjev, prijava


async def dohvati_s_ogranicenjem(session, zaglavlja, kamera_id, semafor):
    async with semafor:
        status, _, _ = await posalji_zahtjev(session, zaglavlja, kamera_id)
        return status


def ispisi(naziv, trajanje, statusi):
    print(f"{naziv}: {trajanje:.2f} s, uspješnih očitanja: {statusi.count(200)}/{len(statusi)}")


async def main():
    async with aiohttp.ClientSession() as session:
        zaglavlja = await prijava(session)
        async with session.get(f"{BASE_URL}/kamere", headers=zaglavlja) as response:
            kamere = await response.json()
        kamera_ids = [kamera["kamera_id"] for kamera in kamere]

        # sekvencijalno: jedno očitanje po jedno
        start = time.perf_counter()
        statusi = []
        for kamera_id in kamera_ids:
            status, _, _ = await posalji_zahtjev(session, zaglavlja, kamera_id)
            statusi.append(status)
        ispisi("Sekvencijalno", time.perf_counter() - start, statusi)

        # konkurentno, s ograničenjem 2 i 6 aktivnih zahtjeva
        for ogranicenje in (2, 6):
            semafor = asyncio.Semaphore(ogranicenje)
            start = time.perf_counter()
            statusi = await asyncio.gather(
                *[dohvati_s_ogranicenjem(session, zaglavlja, kamera_id, semafor) for kamera_id in kamera_ids]
            )
            ispisi(f"Konkurentno, ograničenje {ogranicenje}", time.perf_counter() - start, statusi)


asyncio.run(main())
