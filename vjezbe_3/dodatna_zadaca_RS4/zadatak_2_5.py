import asyncio
from collections import Counter

import aiohttp

from klijent import posalji_zahtjev, prijava

BROJ_ZAHTJEVA = 160


async def dohvati_s_ponavljanjem(session, zaglavlja, kamera_id):
    max_pokusaja = 3
    odgoda = 0.5
    prvi_status = None

    for pokusaj in range(1, max_pokusaja + 1):
        status, retry_after, _ = await posalji_zahtjev(session, zaglavlja, kamera_id, pokusaj=pokusaj)
        if pokusaj == 1:
            prvi_status = status
        if status == 200:
            return prvi_status, True
        if status not in (429, 503) or pokusaj == max_pokusaja:
            return prvi_status, False

        # kod 429 čekamo onoliko sekundi koliko kaže poslužitelj, inače eksponencijalni backoff
        if status == 429 and retry_after is not None:
            cekanje = float(retry_after)
        else:
            cekanje = odgoda
            odgoda *= 2
        await asyncio.sleep(cekanje)


async def main():
    print(f"Upozorenje: šalje se {BROJ_ZAHTJEVA} zahtjeva na javni poslužitelj. Pokrenite skriptu samo jednom.")

    connector = aiohttp.TCPConnector(limit=BROJ_ZAHTJEVA)
    async with aiohttp.ClientSession(connector=connector) as session:
        zaglavlja = await prijava(session)
        rezultati = await asyncio.gather(
            *[dohvati_s_ponavljanjem(session, zaglavlja, "PU-01") for _ in range(BROJ_ZAHTJEVA)]
        )

    prvi = Counter(prvi_status for prvi_status, _ in rezultati)
    odbijeni = [uspjelo for prvi_status, uspjelo in rezultati if prvi_status == 429]
    print(f"Prvi pokušaji s 200: {prvi[200]}")
    print(f"Prvi pokušaji s 429: {prvi[429]}")
    print(f"Od odbijenih naknadno uspjelo: {sum(odbijeni)}")
    print(f"Od odbijenih ostalo neuspješno nakon tri pokušaja: {len(odbijeni) - sum(odbijeni)}")


asyncio.run(main())
