import asyncio
import time


async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Kamera {kamera_id}: zahtjev poslan")
    await asyncio.sleep(trajanje)
    print(f"Kamera {kamera_id}: odgovor primljen")
    return kamera_id


async def main():
    # (kamera_id, trajanje) za kamere 1, 2 i 3
    kamere = [(1, 3), (2, 1), (3, 2)]

    # sekvencijalno: svaki zahtjev čeka da prethodni završi
    print("--- Sekvencijalno ---")
    start = time.perf_counter()
    rezultati = []
    for kamera_id, trajanje in kamere:
        rezultat = await posalji_zahtjev(kamera_id, trajanje)
        rezultati.append(rezultat)
    kraj = time.perf_counter()
    print(f"Rezultati: {rezultati}")
    print(f"Trajanje: {kraj - start:.2f} s")

    # konkurentno: svi zahtjevi čekaju istodobno
    print("--- Konkurentno ---")
    start = time.perf_counter()
    rezultati = await asyncio.gather(
        posalji_zahtjev(1, 3),
        posalji_zahtjev(2, 1),
        posalji_zahtjev(3, 2),
    )
    kraj = time.perf_counter()
    print(f"Rezultati: {rezultati}")
    print(f"Trajanje: {kraj - start:.2f} s")


asyncio.run(main())
