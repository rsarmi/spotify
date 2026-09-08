#!/usr/bin/env python3
"""
Script para crear una playlist de Spotify con canciones atmosféricas y profundas,
inspirada en Spanish Sahara de Foals.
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

# 111 canciones atmosféricas y profundas
DEEP_ATMOSPHERIC_SONGS = [
    # El núcleo original (1-25)
    ("Spanish Sahara", "Foals"),
    ("Breezeblocks", "alt-J"),
    ("Fitzpleasure", "alt-J"),
    ("Dissolve Me", "alt-J"),
    ("Exit Music (For a Film)", "Radiohead"),
    ("How to Disappear Completely", "Radiohead"),
    ("Pyramid Song", "Radiohead"),
    ("All I Need", "Radiohead"),
    ("The Rip", "Portishead"),
    ("Roads", "Portishead"),
    ("Teardrop", "Massive Attack"),
    ("Paradise Circus", "Massive Attack"),
    ("Skinny Love", "Bon Iver"),
    ("Holocene", "Bon Iver"),
    ("re: stacks", "Bon Iver"),
    ("Motion Picture Soundtrack", "Radiohead"),
    ("Intro", "The xx"),
    ("Angels", "The xx"),
    ("To Build a Home", "The Cinematic Orchestra"),
    ("Arrival of the Birds", "The Cinematic Orchestra"),
    ("What the Water Gave Me", "Florence + The Machine"),
    ("Never Let Me Go", "Florence + The Machine"),
    ("The Suburbs", "Arcade Fire"),
    ("Sprawl II (Mountains Beyond Mountains)", "Arcade Fire"),
    ("A Certain Romance", "Arctic Monkeys"),

    # Post-rock épico (26-40)
    ("Your Hand in Mine", "Explosions in the Sky"),
    ("First Breath After Coma", "Explosions in the Sky"),
    ("The Only Moment We Were Alone", "Explosions in the Sky"),
    ("Postcard from 1952", "Explosions in the Sky"),
    ("Hoppípolla", "Sigur Rós"),
    ("Glósóli", "Sigur Rós"),
    ("Svefn-g-englar", "Sigur Rós"),
    ("Untitled #3 (Samskeyti)", "Sigur Rós"),
    ("Varúð", "Sigur Rós"),
    ("Storm", "Godspeed You! Black Emperor"),
    ("East Hastings", "Godspeed You! Black Emperor"),
    ("The Birth and Death of the Day", "Explosions in the Sky"),
    ("Welcome, Ghosts", "Explosions in the Sky"),
    ("New Grass", "Talk Talk"),
    ("Ascension Day", "Talk Talk"),

    # Melancolía íntima (41-55)
    ("Youth", "Daughter"),
    ("Smother", "Daughter"),
    ("Medicine", "Daughter"),
    ("From Gold", "Novo Amor"),
    ("Anchor", "Novo Amor"),
    ("Carry You", "Novo Amor"),
    ("Bloom", "The Paper Kites"),
    ("Poison & Wine", "The Civil Wars"),
    ("The Wolves (Act I and II)", "Bon Iver"),
    ("Flume", "Bon Iver"),
    ("Perth", "Bon Iver"),
    ("8 (circle)", "Bon Iver"),
    ("Roslyn", "Bon Iver"),
    ("Blood Bank", "Bon Iver"),

    # Atmósfera oscura y trip-hop (55-69)
    ("Angel", "Massive Attack"),
    ("Unfinished Sympathy", "Massive Attack"),
    ("Protection", "Massive Attack"),
    ("Mezzanine", "Massive Attack"),
    ("Glory Box", "Portishead"),
    ("Wandering Star", "Portishead"),
    ("Numb", "Portishead"),
    ("Mysterons", "Portishead"),
    ("Strangers", "Portishead"),
    ("Only You", "Portishead"),
    ("Half Light I", "Arcade Fire"),
    ("My Body Is a Cage", "Arcade Fire"),
    ("Afterlife", "Arcade Fire"),
    ("Deep Blue", "Arcade Fire"),
    ("Tunnels", "Arcade Fire"),

    # Indie atmosférico (70-84)
    ("Taro", "alt-J"),
    ("Something Good", "alt-J"),
    ("Matilda", "alt-J"),
    ("Warm Foothills", "alt-J"),
    ("Late Night", "Foals"),
    ("What Went Down", "Foals"),
    ("Birch Tree", "Foals"),
    ("Neptune", "Foals"),
    ("Moon", "Foals"),
    ("VCR", "The xx"),
    ("Crystalised", "The xx"),
    ("Shelter", "The xx"),
    ("On Hold", "The xx"),
    ("I Dare You", "The xx"),
    ("Infinity", "The xx"),

    # Épica emocional y crescendos (85-100)
    ("Cosmic Love", "Florence + The Machine"),
    ("Shake It Out", "Florence + The Machine"),
    ("Seven Devils", "Florence + The Machine"),
    ("Rabbit Heart (Raise It Up)", "Florence + The Machine"),
    ("Street Spirit (Fade Out)", "Radiohead"),
    ("Let Down", "Radiohead"),
    ("Nude", "Radiohead"),
    ("Reckoner", "Radiohead"),
    ("Videotape", "Radiohead"),
    ("Daydreaming", "Radiohead"),
    ("True Love Waits", "Radiohead"),
    ("Wake Up", "Arcade Fire"),
    ("No Cars Go", "Arcade Fire"),
    ("Midnight City", "M83"),
    ("Outro", "M83"),

    # Adiciones finales (101-111)
    ("The Mighty Rio Grande", "This Will Destroy You"),
    ("Take Me Somewhere Nice", "Mogwai"),
    ("Together Alone", "Hammock"),
    ("Saturn", "Sleeping at Last"),
    ("Flightless Bird, American Mouth", "Iron & Wine"),
    ("The Wilhelm Scream", "James Blake"),
    ("Retrograde", "James Blake"),
    ("Archangel", "Burial"),
    ("Space Song", "Beach House"),
    ("Myth", "Beach House"),
    ("Apocalypse", "Cigarettes After Sex"),
    ("White Winter Hymnal", "Fleet Foxes"),
    ("Helplessness Blues", "Fleet Foxes"),
    ("About Today", "The National"),
    ("Vanderlyle Crybaby Geeks", "The National"),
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
    # Spotify limita a 100 tracks por request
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
    total_songs = len(DEEP_ATMOSPHERIC_SONGS)

    print("=" * 70)
    print("  Creador de Playlist: Deep Atmospheric")
    print("  Inspirada en Spanish Sahara - Foals")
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
    print(f"\n[3/4] Buscando las {total_songs} canciones atmosfericas...")
    track_uris = []
    not_found = []

    for i, (song, artist) in enumerate(DEEP_ATMOSPHERIC_SONGS, 1):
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
        "Deep Atmospheric",
        "Canciones atmosféricas y profundas. Construcciones épicas, melancolía envolvente, catarsis emocional. Inspirada en Spanish Sahara de Foals. Post-rock, trip-hop, indie atmosférico."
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
