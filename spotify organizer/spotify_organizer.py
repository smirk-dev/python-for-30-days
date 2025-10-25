import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
from spotipy import Spotify
import time

# ==== 1. AUTHENTICATION ====
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id="6824ba14a5ef494da520885cc0146d19",
    client_secret="28f13bc3dc114d80abd415b5f5991a38",
    redirect_uri="http://127.0.0.1:8888/callback/",
    scope="playlist-read-private playlist-modify-private playlist-modify-public"
))

# ==== 2. FETCH SONGS FROM YOUR PLAYLIST ====
playlist_id = "2W4zZcSzv1artzm1N4Q2cl"  # Get this from the playlist link
results = sp.playlist_items(playlist_id, additional_types=['track'])
tracks = results['items']

while results['next']:
    results = sp.next(results)
    tracks.extend(results['items'])

track_ids = [item['track']['id'] for item in tracks if item['track']]


# ==== 3. GET AUDIO FEATURES ====
features = []
for i in range(0, len(track_ids), 100):
    features.extend(sp.audio_features(track_ids[i:i+100]))

# ==== 4. CLASSIFY SONGS BY MOOD ====
# Define simple rules based on valence (happiness) and energy
categories = {
    "Chill Vibes": [],
    "Energetic": [],
    "Sad Songs": [],
    "Happy Vibes": []
}

for track, feature in zip(tracks, features):
    if not feature: continue  # skip if missing

    valence = feature['valence']
    energy = feature['energy']
    tid = track['track']['id']

    if valence < 0.4 and energy < 0.4:
        categories["Sad Songs"].append(tid)
    elif valence > 0.6 and energy > 0.6:
        categories["Happy Vibes"].append(tid)
    elif energy > 0.7:
        categories["Energetic"].append(tid)
    else:
        categories["Chill Vibes"].append(tid)

# ==== 5. CREATE NEW PLAYLISTS AND ADD SONGS ====
user_id = sp.current_user()["id"]

for category, songs in categories.items():
    if not songs:
        continue
    new_playlist = sp.user_playlist_create(user=user_id, name=category, public=False)
    for i in range(0, len(songs), 100):
        sp.playlist_add_items(new_playlist['id'], songs[i:i+100])
    print(f"✅ Created '{category}' with {len(songs)} songs.")

