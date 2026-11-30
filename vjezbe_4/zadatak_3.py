import asyncio


async def dohvati_brzinu(kamera_id):
    if kamera_id == 1:
        await asyncio.sleep(0.2)
        return 48
    if kamera_id == 2:
        await asyncio.sleep(2)
        return 65
    if kamera_id == 3:
        await asyncio.sleep(0.1)
        raise ConnectionError("veza prekinuta")
    await asyncio.sleep(0.4)
    return 52


async def obradi_ocitanje(kamera_id):
    # vremensko ograničenje postavljamo na svaki pojedini dohvat
    try:
        brzina = await asyncio.wait_for(dohvati_brzinu(kamera_id), timeout=1)
        return kamera_id, brzina, None
    except asyncio.TimeoutError:
        return kamera_id, None, "istek vremena"
    except ConnectionError:
        return kamera_id, None, "greška veze"


async def main():
    zadaci = [obradi_ocitanje(kamera_id) for kamera_id in range(1, 5)]
    rezultati = await asyncio.gather(*zadaci)

    brzine = []
    for kamera_id, brzina, razlog in rezultati:
        if brzina is not None:
            print(f"Kamera {kamera_id}: {brzina} km/h")
            brzine.append(brzina)
        else:
            print(f"Kamera {kamera_id}: neuspjeh ({razlog})")

    if brzine:
        print(f"Prosječna brzina: {sum(brzine) / len(brzine)} km/h")
    else:
        print("Nijedna kamera nije vratila brzinu.")


asyncio.run(main())
