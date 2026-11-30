import asyncio

# koliko kameri treba za odgovor u pojedinom pokušaju
trajanja = {1: 0.8, 2: 0.6, 3: 0.1}


async def dohvati_brzinu(pokusaj):
    await asyncio.sleep(trajanja[pokusaj])
    return 54


async def dohvati_s_ponavljanjem():
    max_pokusaja = 3
    odgoda = 0.5

    for pokusaj in range(1, max_pokusaja + 1):
        print(f"Pokušaj {pokusaj}/{max_pokusaja}")
        try:
            brzina = await asyncio.wait_for(dohvati_brzinu(pokusaj), timeout=0.3)
            print(f"Pokušaj {pokusaj}: uspjeh, {brzina} km/h")
            return brzina
        except asyncio.TimeoutError:
            print(f"Pokušaj {pokusaj}: istek vremena")
            if pokusaj == max_pokusaja:
                print("Neuspjeh: kamera nije odgovorila na vrijeme.")
                return None
            print(f"Čekam {odgoda} s prije sljedećeg pokušaja")
            await asyncio.sleep(odgoda)
            odgoda *= 2


async def main():
    print("--- Slučaj 1: treći pokušaj traje 0.1 s ---")
    await dohvati_s_ponavljanjem()

    print("--- Slučaj 2: treći pokušaj traje 0.8 s ---")
    trajanja[3] = 0.8
    await dohvati_s_ponavljanjem()


asyncio.run(main())
