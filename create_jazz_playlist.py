#!/usr/bin/env python3
"""
Script para crear una playlist de Spotify con las 25 canciones más épicas del jazz.
"""

import requests
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, parse_qs, urlparse
import base64
import json

# Credenciales de Spotify
CLIENT_ID = "30e3bdb07a79463d90cd89c5d3052eba"
CLIENT_SECRET = os.environ["SPOTIFY_CLIENT_SECRET"]  # export SPOTIFY_CLIENT_SECRET=... antes de ejecutar
REDIRECT_URI = "http://127.0.0.1:8888/callback"

# Scopes necesarios para crear playlists
SCOPES = "playlist-modify-public playlist-modify-private"

# Las 25 canciones más épicas del jazz
EPIC_JAZZ_SONGS = [
    ("Take Five", "Dave Brubeck"),
    ("So What", "Miles Davis"),
    ("A Love Supreme", "John Coltrane"),
    ("Round Midnight", "Thelonious Monk"),
    ("My Favorite Things", "John Coltrane"),
    ("Blue in Green", "Miles Davis"),
    ("Moanin'", "Art Blakey"),
    ("Cantaloupe Island", "Herbie Hancock"),
    ("Goodbye Pork Pie Hat", "Charles Mingus"),
    ("Giant Steps", "John Coltrane"),
    ("Maiden Voyage", "Herbie Hancock"),
    ("Autumn Leaves", "Bill Evans"),
    ("All Blues", "Miles Davis"),
    ("Freddie Freeloader", "Miles Davis"),
    ("Waltz for Debby", "Bill Evans"),
    ("Stolen Moments", "Oliver Nelson"),
    ("Song for My Father", "Horace Silver"),
    ("Watermelon Man", "Herbie Hancock"),
    ("Birdland", "Weather Report"),
    ("Spain", "Chick Corea"),
    ("Chameleon", "Herbie Hancock"),
    ("Footprints", "Wayne Shorter"),
    ("Blue Train", "John Coltrane"),
    ("Summertime", "Miles Davis"),
    ("In a Sentimental Mood", "Duke Ellington John Coltrane"),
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
        pass  # Silenciar logs del servidor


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
    print("=" * 60)
    print("  Creador de Playlist: Top 25 Jazz Epico")
    print("=" * 60)

    # Paso 1: Autenticación
    print("\n[1/4] Iniciando autenticacion con Spotify...")
    print("      Se abrira tu navegador para autorizar la aplicacion.\n")

    # Iniciar servidor local para capturar el callback
    server = HTTPServer(('127.0.0.1', 8888), CallbackHandler)
    server.auth_code = None

    # Abrir navegador con URL de autorización
    auth_url = get_auth_url()

    print(f"      Abre esta URL en tu navegador:\n")
    print(f"      {auth_url}\n")

    # Intentar abrir navegador (puede fallar en WSL)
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

    # Obtener token de acceso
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
    print("\n[3/4] Buscando las 25 canciones mas epicas del jazz...")
    track_uris = []

    for i, (song, artist) in enumerate(EPIC_JAZZ_SONGS, 1):
        uri = search_track(token, song, artist)
        if uri:
            track_uris.append(uri)
            print(f"      [{i:2d}/25] Encontrada: {song} - {artist}")
        else:
            print(f"      [{i:2d}/25] No encontrada: {song} - {artist}")

    print(f"\n      Total de canciones encontradas: {len(track_uris)}/25")

    # Paso 4: Crear playlist y agregar canciones
    print("\n[4/4] Creando playlist...")

    playlist = create_playlist(
        token,
        user_id,
        "Top 25 Jazz Epico",
        "Las 25 canciones mas epicas e influyentes del jazz. Desde el bebop hasta el fusion."
    )

    if not playlist:
        print("      ERROR: No se pudo crear la playlist.")
        return

    print(f"      Playlist creada: {playlist['name']}")

    # Agregar canciones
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
