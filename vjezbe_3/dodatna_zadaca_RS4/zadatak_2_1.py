import asyncio

import aiohttp

from klijent import posalji_zahtjev, prijava


async def main():
    async with aiohttp.ClientSession() as session:
        zaglavlja = await prijava(session)

        status, _, _ = await posalji_zahtjev(session, zaglavlja, "PU-02", scenarij="normalno")
        print(f"PU-02, normalno: status {status}")

        for pokusaj in (1, 2):
            status, _, _ = await posalji_zahtjev(session, zaglavlja, "PU-02", scenarij="poteskoce", pokusaj=pokusaj)
            print(f"PU-02, poteskoce, pokusaj={pokusaj}: status {status}")


asyncio.run(main())
