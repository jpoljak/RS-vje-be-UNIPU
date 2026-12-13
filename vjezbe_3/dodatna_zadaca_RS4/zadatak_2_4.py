import asyncio
from collections import Counter

import aiohttp

from klijent import posalji_zahtjev, prijava

BROJ_ZAHTJEVA = 160


async def main():
    print(f"Upozorenje: šalje se {BROJ_ZAHTJEVA} zahtjeva na javni poslužitelj. Pokrenite skriptu samo jednom.")

    # bez semafora, ali s limitom veza dovoljno velikim da svih 160 zahtjeva bude aktivno
    connector = aiohttp.TCPConnector(limit=BROJ_ZAHTJEVA)
    async with aiohttp.ClientSession(connector=connector) as session:
        zaglavlja = await prijava(session)
        rezultati = await asyncio.gather(
            *[posalji_zahtjev(session, zaglavlja, "PU-01") for _ in range(BROJ_ZAHTJEVA)]
        )

    statusi = Counter(status for status, _, _ in rezultati)
    retry_after = {vrijednost for status, vrijednost, _ in rezultati if status == 429}
    print(f"Prvi pokušaji s 200: {statusi[200]}")
    print(f"Prvi pokušaji s 429: {statusi[429]}")
    print(f"Ostali ishodi: { {s: n for s, n in statusi.items() if s not in (200, 429)} }")
    print(f"Retry-After kod 429: {retry_after if retry_after else 'nije bilo odgovora 429'}")


asyncio.run(main())
