import os

import aiohttp

# adresu možemo zamijeniti varijablom okruženja (npr. za testiranje na lokalnom poslužitelju)
BASE_URL = os.environ.get("RS_BASE_URL", "https://fipubot.unipu.hr/rs3")


async def prijava(session):
    # email i lozinka čitaju se iz varijabli okruženja, nikad iz koda
    email = os.environ.get("RS_EMAIL")
    lozinka = os.environ.get("RS_LOZINKA")
    if not email or not lozinka:
        raise SystemExit("Postavite varijable okruženja RS_EMAIL i RS_LOZINKA.")

    podaci = {"unipu_email": email, "lozinka": lozinka}
    async with session.post(f"{BASE_URL}/auth/login", json=podaci) as response:
        if response.status != 200:
            raise SystemExit(f"Prijava nije uspjela (status {response.status}).")
        odgovor = await response.json()

    return {"Authorization": f"Bearer {odgovor['access_token']}"}


async def posalji_zahtjev(session, zaglavlja, kamera_id, interval="jutro", scenarij="normalno", pokusaj=1):
    # vraća (status, vrijednost zaglavlja Retry-After, JSON očitanja); status je None kod mrežne greške
    url = f"{BASE_URL}/kamere/{kamera_id}/ocitanje"
    parametri = {"interval": interval, "scenarij": scenarij, "pokusaj": pokusaj}
    try:
        async with session.get(url, params=parametri, headers=zaglavlja) as response:
            podaci = await response.json() if response.status == 200 else None
            return response.status, response.headers.get("Retry-After"), podaci
    except aiohttp.ClientError:
        return None, None, None
