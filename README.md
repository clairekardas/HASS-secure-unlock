![Logo](https://github.com/clairekardas/HASS-secure-unlock/blob/main/.github/image.png?raw=true)

# HASS Secure Unlock
A simple, secure Flask web app to unlock a door using a 6-digit code with Cloudflare Turnstile CAPTCHA protection and a Home Assistant webhook trigger.

## In Action
![Usage](https://github.com/clairekardas/HASS-secure-unlock/blob/main/.github/usage.gif?raw=true)


## Features

- **6-digit numeric password input** in a pretty responsive UI
- secure bcrypt password hashing generated on first run
- Integration with **Cloudflare Turnstile CAPTCHA**
- Sends a **webhook POST request** to Home Assistant to trigger the door unlock
- **IP-based rate limiting** on unlock attempts
- Designed for running in Docker containers (tested on Unraid)
- Use **Nginx Proxy Manager** to expose to the internet without requiring port forwarding
- **Never expose** your Home Assistant instance or webhook to the public internet
- Can be installed as a PWA (In Safari go to Share -> Add to Homescreen)

## Prerequisites
- A Home Assistant instance with an accessible webhook URL
- Cloudflare Turnstile site and secret keys
- A door that can be integrated into Home Assistant (I tested Nuki and Switchbot Button Pushers, for physical intercom switches)

## Installation & Setup

1. Clone the repository (e.g. to your /appdata/ directory on Unraid)
2. Run `docker build -t hass-secure-unlock:latest`

2. **Set up environment variables**

You need the following environment variables configured:

| Variable                | Description                                                  |
|-------------------------|--------------------------------------------------------------|
| `WEBAPP_PASSWORD_HASH`  | Hashed form of your 6-digit unlock code (see below)          |
| `HOME_ASSISTANT_WEBHOOK_URL` | The Home Assistant webhook URL to trigger the unlock       |
| `CLOUDFLARE_TURNSTILE_SITE_KEY` | Your Cloudflare Turnstile site key                        |
| `CLOUDFLARE_TURNSTILE_SECRET_KEY` | Your Cloudflare Turnstile secret key                    |
| `FLASK_SECRET_KEY`      | Flask app secret key for session management (random string)  |

## Password Hash Setup (First Run)

- Run the container without `WEBAPP_PASSWORD_HASH` set and generate it with **docker exec -it hass-secure-unlock python app.py --setup**
- **Copy the generated hash** and set it in your environment variable `WEBAPP_PASSWORD_HASH`.
- Restart the container/app with the `WEBAPP_PASSWORD_HASH` set.

Alternatively, use this small Python snippet locally:

> <code>from werkzeug.security import generate_password_hash
>pw = input("Enter 6-digit password: ").strip()
>print(generate_password_hash(pw))</code>

## **Access the web UI at:**
`http://localhost:5027/`

## **Exposing to the internet safely**

- Use Nginx Proxy Manager to expose the container securely with HTTPS
- No port forwarding is required
- Only this unlock app is exposed, your Home Assistant instance and webhook remain private
