#!/usr/bin/env python3
"""
Script para crear una playlist de Spotify con canciones que suenan increíble
en un estéreo de alta calidad. Jazz, funk, soul, fusión.
"""

import requests
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, parse_qs, urlparse
import base64

# Credenciales de Spotify
CLIENT_ID = "30e3bdb07a79463d90cd89c5d3052eba"
CLIENT_SECRET = os.environ["SPOTIFY_CLIENT_SECRET"]  # export SPOTIFY_CLIENT_SECRET=... antes de ejecutar
REDIRECT_URI = "http://127.0.0.1:8888/callback"

# Scopes necesarios para crear playlists
SCOPES = "playlist-modify-public playlist-modify-private"

# 114 canciones para audiófilos - jazz, funk, soul, fusión
AUDIOPHILE_SONGS = [
    # Jazz moderno épico (1-20)
    ("Street Fighter Mas", "Kamasi Washington"),
    ("Keep On", "Alpha Mist"),
    ("Fists of Fury", "Kamasi Washington"),
    ("The Rhythm Changes", "Kamasi Washington"),
    ("Truth", "Kamasi Washington"),
    ("Devotion", "Alpha Mist"),
    ("Mulatu", "Alpha Mist"),
    ("Run", "Ezra Collective"),
    ("Chapter 7", "Ezra Collective"),
    ("You Can't Steal My Joy", "Ezra Collective"),
    ("Promises", "Floating Points"),
    ("Movement 5", "Floating Points"),
    ("Binky", "Snarky Puppy"),
    ("What About Me?", "Snarky Puppy"),
    ("Lingus", "Snarky Puppy"),
    ("Shofukan", "Snarky Puppy"),
    ("September", "Snarky Puppy"),
    ("The Landing", "Yussef Dayes"),
    ("Rust", "Yussef Dayes"),
    ("Love Is the Message", "Yussef Dayes"),

    # Funk y soul que golpea (21-40)
    ("Get Up Offa That Thing", "James Brown"),
    ("Give Up the Funk (Tear the Roof off the Sucker)", "Parliament"),
    ("Flash Light", "Parliament"),
    ("Atomic Dog", "George Clinton"),
    ("Maggot Brain", "Funkadelic"),
    ("Good Times", "Chic"),
    ("Le Freak", "Chic"),
    ("I Want You Back", "The Jackson 5"),
    ("Superstition", "Stevie Wonder"),
    ("Sir Duke", "Stevie Wonder"),
    ("Chameleon", "Herbie Hancock"),
    ("Watermelon Man", "Herbie Hancock"),
    ("Actual Proof", "Herbie Hancock"),
    ("Butterfly", "Herbie Hancock"),
    ("School Days", "Stanley Clarke"),
    ("Silly Putty", "Stanley Clarke"),
    ("Teen Town", "Weather Report"),
    ("Birdland", "Weather Report"),
    ("September", "Earth, Wind & Fire"),
    ("Let's Groove", "Earth, Wind & Fire"),

    # Neo-soul y R&B con producción exquisita (41-55)
    ("Untitled (How Does It Feel)", "D'Angelo"),
    ("Really Love", "D'Angelo"),
    ("Sugah Daddy", "D'Angelo"),
    ("Me and Those Dreamin' Eyes of Mine", "D'Angelo"),
    ("Tyrone", "Erykah Badu"),
    ("On & On", "Erykah Badu"),
    ("Didn't Cha Know", "Erykah Badu"),
    ("Golden", "Jill Scott"),
    ("A Long Walk", "Jill Scott"),
    ("Come Over", "Aaliyah"),
    ("Best Part", "Daniel Caesar"),
    ("Get You", "Daniel Caesar"),
    ("All the Stars", "Kendrick Lamar"),
    ("Wesley's Theory", "Kendrick Lamar"),
    ("These Walls", "Kendrick Lamar"),

    # Afrobeat y grooves africanos (56-70)
    ("Zombie", "Fela Kuti"),
    ("Water No Get Enemy", "Fela Kuti"),
    ("Sorrow Tears and Blood", "Fela Kuti"),
    ("Lady", "Fela Kuti"),
    ("Let Me Know", "Antibalas"),
    ("Dirty Money", "Antibalas"),
    ("Time & Space", "Ebo Taylor"),
    ("Love and Death", "Ebo Taylor"),
    ("Agboju Logun", "Tony Allen"),
    ("Asiko", "Tony Allen"),
    ("Cosmosis", "KOKOROKO"),
    ("Abusey Junction", "KOKOROKO"),
    ("We Out Here", "KOKOROKO"),
    ("Yègellé Tezeta", "Mulatu Astatke"),
    ("Yekermo Sew", "Mulatu Astatke"),

    # Fusión moderna y productores (71-85)
    ("Masqualero", "Yussef Kamaal"),
    ("Joint 17", "Yussef Kamaal"),
    ("Strings of Light", "Yussef Kamaal"),
    ("Black Focus", "Yussef Kamaal"),
    ("Made in Abyss", "Tom Misch"),
    ("Nightrider", "Tom Misch"),
    ("Tidal Wave", "Tom Misch"),
    ("Kyiv", "Tom Misch"),
    ("Lost in Paris", "Tom Misch"),
    ("It Runs Through Me", "Tom Misch"),
    ("Disco Yes", "Tom Misch"),
    ("Heritage", "Mark de Clive-Lowe"),
    ("Memories of Nanzenji", "Mark de Clive-Lowe"),
    ("So Many Colours", "Khruangbin"),
    ("Evan Finds the Third Room", "Khruangbin"),

    # Clásicos audiophile (86-100)
    ("So What", "Miles Davis"),
    ("Freddie Freeloader", "Miles Davis"),
    ("Footprints", "Wayne Shorter"),
    ("Spain", "Chick Corea"),
    ("Naima", "John Coltrane"),
    ("My Favorite Things", "John Coltrane"),
    ("Moanin'", "Art Blakey"),
    ("A Night in Tunisia", "Art Blakey"),
    ("Maiden Voyage", "Herbie Hancock"),
    ("Cantaloupe Island", "Herbie Hancock"),
    ("Take Five", "Dave Brubeck"),
    ("Bésame Mucho", "Diana Krall"),
    ("Boulevard of Broken Dreams", "Diana Krall"),
    ("Compared to What", "Les McCann"),
    ("River Man", "Nick Drake"),

    # Adiciones finales (101-114)
    ("Them Changes", "Thundercat"),
    ("Dragonball Durag", "Thundercat"),
    ("Afro Blue", "Robert Glasper"),
    ("Black Radio", "Robert Glasper Experiment"),
    ("Time Moves Slow", "BADBADNOTGOOD"),
    ("Confessions", "BADBADNOTGOOD"),
    ("Nakamarra", "Hiatus Kaiyote"),
    ("Breathing Underwater", "Hiatus Kaiyote"),
    ("Dean Town", "Vulfpeck"),
    ("Funky Duck", "Vulfpeck"),
    ("Cissy Strut", "The Meters"),
    ("Look-Ka Py Py", "The Meters"),
    ("Strasbourg / St. Denis", "Roy Hargrove"),
    ("Forget Regret", "Roy Hargrove"),
]


class CallbackHandler(BaseHTTPRequestHandler):
    """Handler para capturar el código de autorización."""

    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        if 'code' in query:
            self.server.auth_code = query['code'][0]
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"""
                <html><body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1>Autenticacion exitosa!</h1>
                <p>Puedes cerrar esta ventana y volver a la terminal.</p>
                </body></html>
            """)
        else:
            self.server.auth_code = None
            self.send_response(400)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def get_auth_url():
    """Genera la URL de autorización."""
    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES,
    }
    return f"https://accounts.spotify.com/authorize?{urlencode(params)}"


def get_access_token(auth_code):
    """Intercambia el código por un token de acceso."""
    auth_header = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()

    response = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={
            "Authorization": f"Basic {auth_header}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data={
            "grant_type": "authorization_code",
            "code": auth_code,
            "redirect_uri": REDIRECT_URI,
        },
    )

    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        print(f"Error obteniendo token: {response.text}")
        return None


def get_user_id(token):
    """Obtiene el ID del usuario actual."""
    response = requests.get(
        "https://api.spotify.com/v1/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    return response.json()["id"]


def search_track(token, song_name, artist_name):
    """Busca una canción en Spotify."""
    query = f"track:{song_name} artist:{artist_name}"
    response = requests.get(
        "https://api.spotify.com/v1/search",
        headers={"Authorization": f"Bearer {token}"},
        params={"q": query, "type": "track", "limit": 1},
    )

    data = response.json()
    tracks = data.get("tracks", {}).get("items", [])

    if tracks:
        return tracks[0]["uri"]
    return None


def create_playlist(token, user_id, name, description):
    """Crea una nueva playlist."""
    response = requests.post(
        f"https://api.spotify.com/v1/users/{user_id}/playlists",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "name": name,
            "description": description,
            "public": True,
        },
    )

    if response.status_code == 201:
        return response.json()
    else:
        print(f"Error creando playlist: {response.text}")
        return None


def add_tracks_to_playlist(token, playlist_id, track_uris):
    """Agrega canciones a una playlist (máximo 100 por request)."""
    for i in range(0, len(track_uris), 100):
        batch = track_uris[i:i + 100]
        response = requests.post(
            f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={"uris": batch},
        )
        if response.status_code != 201:
            return False
    return True


def main():
    total_songs = len(AUDIOPHILE_SONGS)

    print("=" * 70)
    print("  Creador de Playlist: Audiophile Jazz-Funk-Soul")
    print("  Canciones que suenan increíble en un estéreo de calidad")
    print("=" * 70)

    # Paso 1: Autenticación
    print("\n[1/4] Iniciando autenticacion con Spotify...")
    print("      Se abrira tu navegador para autorizar la aplicacion.\n")

    server = HTTPServer(('127.0.0.1', 8888), CallbackHandler)
    server.auth_code = None

    auth_url = get_auth_url()

    print(f"      Abre esta URL en tu navegador:\n")
    print(f"      {auth_url}\n")

    try:
        webbrowser.open(auth_url)
    except:
        pass

    print("      Esperando autorizacion...")
    server.handle_request()

    if not server.auth_code:
        print("      ERROR: No se pudo obtener el codigo de autorizacion.")
        return

    print("      Autorizacion recibida!")

    token = get_access_token(server.auth_code)
    if not token:
        print("      ERROR: No se pudo obtener el token de acceso.")
        return

    print("      Token obtenido exitosamente!")

    # Paso 2: Obtener ID de usuario
    print("\n[2/4] Obteniendo informacion del usuario...")
    user_id = get_user_id(token)
    print(f"      Usuario: {user_id}")

    # Paso 3: Buscar canciones
    print(f"\n[3/4] Buscando las {total_songs} canciones audiophile...")
    track_uris = []
    not_found = []

    for i, (song, artist) in enumerate(AUDIOPHILE_SONGS, 1):
        uri = search_track(token, song, artist)
        if uri:
            track_uris.append(uri)
            print(f"      [{i:3d}/{total_songs}] ✓ {song} - {artist}")
        else:
            not_found.append((song, artist))
            print(f"      [{i:3d}/{total_songs}] ✗ {song} - {artist}")

    print(f"\n      Total de canciones encontradas: {len(track_uris)}/{total_songs}")

    if not_found:
        print(f"\n      Canciones no encontradas ({len(not_found)}):")
        for song, artist in not_found:
            print(f"        - {song} - {artist}")

    # Paso 4: Crear playlist y agregar canciones
    print("\n[4/4] Creando playlist...")

    playlist = create_playlist(
        token,
        user_id,
        "Audiophile: Jazz-Funk-Soul",
        "Canciones que suenan increíble en un buen estéreo. Producción impecable, bajos profundos, baterías con presencia, metales brillantes. Jazz moderno, funk, soul, fusión, afrobeat."
    )

    if not playlist:
        print("      ERROR: No se pudo crear la playlist.")
        return

    print(f"      Playlist creada: {playlist['name']}")

    if track_uris:
        if add_tracks_to_playlist(token, playlist["id"], track_uris):
            print(f"      Se agregaron {len(track_uris)} canciones a la playlist!")
        else:
            print("      ERROR: No se pudieron agregar las canciones.")

    print("\n" + "=" * 70)
    print("  COMPLETADO!")
    print(f"  Playlist URL: {playlist['external_urls']['spotify']}")
    print("=" * 70)


if __name__ == "__main__":
    main()
