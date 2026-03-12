print("Starting Moody Tunes...")

from flask import Flask, redirect, request, session, url_for
print("flask imported")
from spotipy.oauth2 import SpotifyOAuth
print("spotipy imported")
from dotenv import load_dotenv
import spotipy
import os

load_dotenv()
print("dotenv loaded")

app = Flask(__name__)
app.secret_key = os.urandom(24)
print("app created")

sp_oauth = SpotifyOAuth(
    client_id=os.getenv("SPOTIFY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI"),
    scope="user-top-read"
)
print("spotify oauth created")

@app.route("/")
def index():
    return """
    <html>
    <head>
        <title>Moody Tunes</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                background-color: #fff;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                font-family: 'Courier New', monospace;
            }
            img { width: 450px; margin-bottom: 30px; margin-right: 50px;}
            a {
                display: inline-block;
                border: 2px solid black;
                padding: 12px 40px;
                text-decoration: none;
                color: black;
                font-family: 'Courier New', monospace;
                font-size: 1em;
                border-radius: 6px;
                transition: all 0.2s;
            }
            a:active { background-color: #1DB954; border-color: #1DB954; color: white; }
            .footer { position: fixed; bottom: 20px; font-size: 0.85em; }
            .about { position: fixed; top: 20px; right: 220px; font-size: 0.85em; text-decoration: none; color: black; }
            .about:active { color: #1DB954; }
            .contact { position: fixed; top: 20px; right: 60px; font-size: 0.85em; text-decoration: none; color: black; }
            .contact:active { color: #1DB954; }
        </style>
    </head>
    <body>
        <img src="/static/moody-tunes-logo.png" alt="Moody Tunes" style="width: 700px; margin-bottom: 10px;">
        <img src="/static/moody-tunes-front-page.png" alt="Moody Tunes mascot">
        <a href="/login">login with Spotify</a>
        <div class="footer">made by Vy</div>
        <a class="about" href="/about">about</a>
        <a class="contact" href="/contact">contact</a>
    </body>
    </html>
    """
@app.route("/about")
def about():
    return """
    <html>
    <head>
        <title>About - Moody Tunes</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                background-color: #fff;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                font-family: 'Courier New', monospace;
                text-align: center;
                padding: 40px;
            }
            h1 { font-size: 1.8em; margin-bottom: 20px; }
            p { max-width: 500px; line-height: 1.8; font-size: 0.95em; }
            .btn { text-decoration: none; color: black; border: 1px solid black; padding: 8px 24px; border-radius: 4px; }
            .btn:active { background-color: #1DB954; border-color: #1DB954; color: white; }
        </style>
    </head>
    <body>
        <img src="/static/moody-tunes-logo.png" alt="Moody Tunes" style="width: 500px; margin-bottom: 20px;">
        <p>Moody Tunes peeks at what you've been listening to this month on Spotify and tells you what your music says about how you're feeling lately.</p>
        <div style="display: flex; gap: 20px; margin-top: 40px;">
            <a class="btn" href="/">home</a>
            <a class="btn" href="/contact">contact</a>
        </div>
    </body>
    </html>
    """

@app.route("/contact")
def contact():
    return """
    <html>
    <head>
        <title>Contact - Moody Tunes</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                background-color: #fff;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                font-family: 'Courier New', monospace;
                text-align: center;
            }
            h1 { font-size: 1.8em; margin-bottom: 20px; }
            p { font-size: 0.95em; margin-bottom: 5px; }
            .email { font-size: 1.1em; font-weight: bold; }
            .home { margin-top: 40px; text-decoration: none; color: black; border: 1px solid black; padding: 8px 24px; border-radius: 4px; }
            .home:active { background-color: #1DB954; border-color: #1DB954; color: white; }
        </style>
    </head>
    <body>
        <h1>Contact</h1>
        <p>Have questions or feedback? Reach out!</p>
        <p class="email">codewithvy@gmail.com</p>
        <a class="home" href="/">home</a>
    </body>
    </html>
    """
    
@app.route("/login")
def login():
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route("/callback")
def callback():
    token_info = sp_oauth.get_access_token(request.args["code"])
    session["token"] = token_info["access_token"]
    return redirect(url_for("results"))

@app.route("/results")
def results():
    import requests as req

    sp = spotipy.Spotify(auth=session["token"])
    top_tracks = sp.current_user_top_tracks(limit=10, time_range="short_term")

    track_list = [
        f"{track['name']} by {track['artists'][0]['name']}"
        for track in top_tracks["items"]
    ]

    track_text = "\n".join(track_list)

    response = req.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": os.getenv("ANTHROPIC_API_KEY"),
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        },
        json={
            "model": "claude-opus-4-5",
            "max_tokens": 100,
            "messages": [{
                "role": "user",
                "content": f"Based on these top songs someone listened to this month, give me ONE mood word within the following options: Melancholy, Euphoric, Romantic, Intense, Dreamy, Nostalgic. Just the single word, nothing else.\n\n{track_text}"
            }]
        }
    )

    mood = response.json()["content"][0]["text"].strip()

    output = f"<h2>This month, you're feeling... {mood}</h2><br>"
    output += "<br>".join(track_list)
    output += '<br><br><a href="/">Home</a>'
    return f"""
    <html>
    <head>
        <title>Moody Tunes</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                background-color: #fff;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                min-height: 100vh;
                font-family: 'Courier New', monospace;
                text-align: center;
                padding: 40px;
            }}
            h2 {{ font-size: 1.8em; margin-bottom: 30px; }}
            .tracks {{ line-height: 2; opacity: 0.7; font-size: 0.95em; }}
            .home {{ margin-top: 40px; text-decoration: none; color: black; border: 1px solid black; padding: 8px 24px; border-radius: 4px; }}
            .home:active {{ background-color: #1DB954; border-color: #1DB954; color: white; }}
        </style>
    </head>
    <body>
        <h2>This month, you're feeling... {mood}</h2>
        <div class="tracks">{'<br>'.join(track_list)}</div>
        <div style="display: flex; gap: 20px; margin-top: 40px;">
            <a class="home" href="/">home</a>
            <a class="home" href="/about">about</a>
            <a class="home" href="/contact">contact</a>
        </div>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(port=8888, debug=True)