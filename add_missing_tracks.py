#!/usr/bin/env python3
"""
Script para añadir las canciones faltantes a la playlist Audiophile.
Nombres corregidos según Spotify.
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

SCOPES = "playlist-modify-public playlist-modify-private"

# ID de tu playlist existente
PLAYLIST_ID = "4hVBBMlyt4fQcSso8jffOr"

# Canciones corregidas - nombres exactos de Spotify
MISSING_SONGS = [
    # Alfa Mist (con F, no PH)
    ("Keep On", "Alfa Mist"),
    ("Devotion", "Alfa Mist"),
    ("Mulatu", "Alfa Mist"),

    # Ezra Collective - canciones alternativas épicas
    ("Ego Killah", "Ezra Collective"),  # Del álbum Where I'm Meant to Be
    ("Victory Dance", "Ezra Collective"),

    # Floating Points - Movement del álbum Promises
    ("Movement 6", "Floating Points"),
    ("Movement 1", "Floating Points"),

    # Yussef Dayes - nombres correctos
    ("Tioga Pass", "Yussef Dayes"),  # De Black Classical Music
    ("Blackboard Blues", "Yussef Dayes"),

    # Snarky Puppy - alternativa a September
    ("Grown Folks", "Snarky Puppy"),

    # Antibalas
    ("Sanctuary", "Antibalas"),

    # Ebo Taylor
    ("Heaven", "Ebo Taylor"),

    # Tony Allen
    ("Stumbling Down", "Tony Allen"),

    # KOKOROKO (sin mayúsculas completas en Spotify)
    ("Something's Going On", "Kokoroko"),
    ("Uman", "Kokoroko"),

    # Yussef Kamaal
    ("Black Focus", "Yussef Kamaal"),  # El álbum/canción principal

    # Tom Misch & Yussef Dayes - nombres correctos del álbum What Kinda Music
    ("What Kinda Music", "Tom Misch"),
    ("Lift Off", "Tom Misch"),

    # Khruangbin - canciones populares
    ("Evan Finds the Third Room", "Khruangbin"),
    ("Friday Morning", "Khruangbin"),
    ("Maria También", "Khruangbin"),

    # Roy Hargrove
    ("Starmaker", "Roy Hargrove"),
]


class CallbackHandler(BaseHTTPRequestHandler):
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
                <p>Puedes cerrar esta ventana.</p>
                </body></html>
            """)
        else:
            self.server.auth_code = None
            self.send_response(400)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def get_auth_url():
    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES,
    }
    return f"https://accounts.spotify.com/authorize?{urlencode(params)}"


def get_access_token(auth_code):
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
    return None


def search_track(token, song_name, artist_name):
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


def add_tracks_to_playlist(token, playlist_id, track_uris):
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
    total_songs = len(MISSING_SONGS)

    print("=" * 60)
    print("  Añadiendo canciones faltantes a Audiophile playlist")
    print("=" * 60)

    print("\n[1/3] Autenticando...")

    server = HTTPServer(('127.0.0.1', 8888), CallbackHandler)
    server.auth_code = None
    auth_url = get_auth_url()

    print(f"\n      {auth_url}\n")

    try:
        webbrowser.open(auth_url)
    except:
        pass

    print("      Esperando autorizacion...")
    server.handle_request()

    if not server.auth_code:
        print("      ERROR: No se pudo obtener autorizacion.")
        return

    token = get_access_token(server.auth_code)
    if not token:
        print("      ERROR: No se pudo obtener token.")
        return

    print("      Token obtenido!")

    print(f"\n[2/3] Buscando {total_songs} canciones...")
    track_uris = []
    not_found = []

    for i, (song, artist) in enumerate(MISSING_SONGS, 1):
        uri = search_track(token, song, artist)
        if uri:
            track_uris.append(uri)
            print(f"      [{i:2d}/{total_songs}] ✓ {song} - {artist}")
        else:
            not_found.append((song, artist))
            print(f"      [{i:2d}/{total_songs}] ✗ {song} - {artist}")

    print(f"\n      Encontradas: {len(track_uris)}/{total_songs}")

    if not_found:
        print(f"\n      No encontradas ({len(not_found)}):")
        for song, artist in not_found:
            print(f"        - {song} - {artist}")

    print(f"\n[3/3] Añadiendo a playlist {PLAYLIST_ID}...")

    if track_uris:
        if add_tracks_to_playlist(token, PLAYLIST_ID, track_uris):
            print(f"      ✓ Se añadieron {len(track_uris)} canciones!")
        else:
            print("      ERROR: No se pudieron añadir.")

    print("\n" + "=" * 60)
    print("  COMPLETADO!")
    print(f"  Playlist: https://open.spotify.com/playlist/{PLAYLIST_ID}")
    print("=" * 60)


if __name__ == "__main__":
    main()
