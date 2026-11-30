import asyncio

import aiohttp

from klijent import BASE_URL, prijava


async def main():
    async with aiohttp.ClientSession() as session:
        # 1. provjera dostupnosti poslužitelja
        async with session.get(f"{BASE_URL}/health") as response:
            print(f"GET /health: status {response.status}, odgovor {await response.json()}")

        # 4. prijava i JWT token
        zaglavlja = await prijava(session)
        print("Prijava uspjela.")

        # 6. popis kamera
        async with session.get(f"{BASE_URL}/kamere", headers=zaglavlja) as response:
            kamere = await response.json()
        for kamera in kamere:
            print(f"{kamera['kamera_id']}: {kamera['grad']}, ulaz {kamera['ulaz']}")


asyncio.run(main())
