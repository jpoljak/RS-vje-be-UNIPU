import asyncio

import aiohttp

from klijent import BASE_URL, prijava


async def posalji(session, zaglavlja):
    parametri = {"scenarij": "poteskoce"}
    async with session.get(f"{BASE_URL}/kamere/RO-02/ocitanje", params=parametri, headers=zaglavlja) as response:
        print(f"Status: {response.status}")
        print(f"Retry-After: {response.headers.get('Retry-After')}")
        print(f"Odgovor: {await response.json()}")


async def main():
    async with aiohttp.ClientSession() as session:
        zaglavlja = await prijava(session)
        try:
            # pokrenite u dogovoreni trenutak, zajedno s ostalim studentima
            await asyncio.wait_for(posalji(session, zaglavlja), timeout=5)
        except asyncio.TimeoutError:
            print("Istek vremena (5 s)")


asyncio.run(main())
