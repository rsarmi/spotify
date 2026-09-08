#!/usr/bin/env python3
"""
Script para crear una playlist de Spotify con las 25 canciones más épicas de brass bands.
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

# Las 25 canciones más épicas de brass bands
EPIC_BRASS_SONGS = [
    # Rebirth Brass Band - New Orleans legends
    ("Feel Like Funkin' It Up", "Rebirth Brass Band"),
    ("Do Whatcha Wanna", "Rebirth Brass Band"),
    ("I Feel Like Funkin' It Up", "Rebirth Brass Band"),

    # Dirty Dozen Brass Band
    ("When The Saints Go Marching In", "Dirty Dozen Brass Band"),
    ("My Feet Can't Fail Me Now", "Dirty Dozen Brass Band"),
    ("Blackbird Special", "Dirty Dozen Brass Band"),

    # Hot 8 Brass Band
    ("Sexual Healing", "Hot 8 Brass Band"),
    ("Ghost Town", "Hot 8 Brass Band"),
    ("What's My Name", "Hot 8 Brass Band"),

    # Youngblood Brass Band
    ("Brooklyn", "Youngblood Brass Band"),
    ("Ain't Nobody", "Youngblood Brass Band"),

    # Hypnotic Brass Ensemble
    ("War", "Hypnotic Brass Ensemble"),
    ("Ballicki Bone", "Hypnotic Brass Ensemble"),
    ("Jupiter", "Hypnotic Brass Ensemble"),

    # Preservation Hall Jazz Band
    ("St. James Infirmary", "Preservation Hall Jazz Band"),
    ("When The Saints Go Marching In", "Preservation Hall Jazz Band"),

    # Trombone Shorty
    ("Do To Me", "Trombone Shorty"),
    ("Here Come The Girls", "Trombone Shorty"),
    ("Backatown", "Trombone Shorty"),
    ("Hurricane Season", "Trombone Shorty"),

    # Brass Against
    ("Wake Up", "Brass Against"),
    ("Killing In The Name", "Brass Against"),

    # Lucky Chops
    ("Danza", "Lucky Chops"),
    ("Funkytown", "Lucky Chops"),

    # Soul Rebels Brass Band
    ("Let Your Mind Be Free", "Soul Rebels Brass Band"),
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
    """Agrega canciones a una playlist."""
    response = requests.post(
        f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={"uris": track_uris},
    )
    return response.status_code == 201


def main():
    total_songs = len(EPIC_BRASS_SONGS)

    print("=" * 60)
    print("  Creador de Playlist: Top Brass Bands Epicas")
    print("=" * 60)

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
    print(f"\n[3/4] Buscando las {total_songs} canciones mas epicas de brass bands...")
    track_uris = []

    for i, (song, artist) in enumerate(EPIC_BRASS_SONGS, 1):
        uri = search_track(token, song, artist)
        if uri:
            track_uris.append(uri)
            print(f"      [{i:2d}/{total_songs}] Encontrada: {song} - {artist}")
        else:
            print(f"      [{i:2d}/{total_songs}] No encontrada: {song} - {artist}")

    print(f"\n      Total de canciones encontradas: {len(track_uris)}/{total_songs}")

    # Paso 4: Crear playlist y agregar canciones
    print("\n[4/4] Creando playlist...")

    playlist = create_playlist(
        token,
        user_id,
        "Top Brass Bands Epicas",
        "Las mejores canciones de brass bands. New Orleans funk, street brass y mas. Rebirth, Dirty Dozen, Hot 8, Trombone Shorty y mas!"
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

    print("\n" + "=" * 60)
    print("  COMPLETADO!")
    print(f"  Playlist URL: {playlist['external_urls']['spotify']}")
    print("=" * 60)


if __name__ == "__main__":
    main()
