#!/usr/bin/env python3
import os
import sys
import re
import argparse
import logging
import traceback
import requests
import time
from getpass import getpass
from flask import (
    Flask, render_template_string, request, redirect,
    url_for, session
)
from werkzeug.security import check_password_hash, generate_password_hash

# Logging config
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

TURNSTILE_VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"

HTML_FORM = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="default">
  <meta name="theme-color" content="#023C40">
  <meta name="apple-mobile-web-app-title" content="Web App">
  <meta name="format-detection" content="telephone=no">
  <meta name='description' content='Unlock using 6 digit password'>
  <meta name='og:title' content='Door unlock'>
  <meta name='og:description' content='Unlock using 6 digit password'>
  <meta name="apple-mobile-web-app-title" content="Door unlock">
  <title>Door unlock</title>
  <meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no" />
  <link rel="icon" type="image/svg+xml"
        href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' height='24px' viewBox='0 -960 960 960' width='24px' fill='%23023c40'%3E%3Cpath d='M240-160h480v-400H240v400Zm240-120q33 0 56.5-23.5T560-360q0-33-23.5-56.5T480-440q-33 0-56.5 23.5T400-360q0 33 23.5 56.5T480-280ZM240-160v-400 400Zm0 80q-33 0-56.5-23.5T160-160v-400q0-33 23.5-56.5T240-640h280v-80q0-83 58.5-141.5T720-920q83 0 141.5 58.5T920-720h-80q0-50-35-85t-85-35q-50 0-85 35t-35 85v80h120q33 0 56.5 23.5T800-560v400q0 33-23.5 56.5T720-80H240Z'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,100..900;1,100..900&display=swap" rel="stylesheet">
  <style>
    html { 
      -webkit-text-size-adjust: 100%;
         }
    body {
      background: #CCD8D8;
      min-height: 100vh;
      margin: 0;
      font-family: "Noto Sans", sans-serif;
      font-optical-sizing: auto;
      font-weight: 600;
      font-style: normal;
      font-variation-settings:
      "wdth" 600;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .card {
      background: #fff;
      border-radius: 24px;
      box-shadow: 0 4px 24px rgba(0,40,120,0.07);
      padding: 44px 18px 32px 18px;
      max-width: 380px;
      width: 70vw;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    .icon {
      background: #023C40;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      width: 54px;
      height: 54px;
      margin-bottom: 20px;
    }
    .icon svg {
      width: 34px;
      height: 34px;
      stroke: #57a372;
      stroke-width: 2;
      fill: #CCC9B8;
      margin-top: 2px;
    }
    h1 {
      font-size: 1.8em;
      font-weight: 700;
      margin: 0 0 10px 0;
      color: #24221F;
      text-align: center;
      font-family: "Noto Sans", sans-serif;
      font-optical-sizing: auto;
      font-weight: 600;
      font-style: normal;
      font-variation-settings:
      "wdth" 600;
    }
    .subtext {
      color: #24221F;
      font-size: 1em;
      margin-bottom: 26px;
      text-align: center;
      font-family: "Noto Sans", sans-serif;
      font-optical-sizing: auto;
      font-weight: 600;
      font-style: normal;
      font-variation-settings:
      "wdth" 400;
      }
    label {
      display: block;
      text-align: left;
      font-size: 0.95em;
      margin-bottom: 6px;
      color: #333;
      font-weight: 500;
      font-family: "Noto Sans", sans-serif;
      font-optical-sizing: auto;
      font-weight: 600;
      font-style: normal;
      font-variation-settings:
      "wdth" 600;
    }
    .input-row {
      margin-bottom: 20px;
      text-align: left;
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    .pw-box-container {
      display: flex;
      gap: 12px;
      justify-content: center;
      margin-top: 12px;
    }
    .pw-box {
      width: 2vw;
      height: 3vw;
      border: 2px solid #C9C6C0;
      border-radius: 12px;
      font-size: 2em;
      text-align: center;
      background: #F4F3EE;
      box-shadow: 0 2px 6px rgba(0,40,120,0.04);
      transition: border 0.2s;
      outline: none;
      font-family: "Noto Sans", sans-serif;
      font-optical-sizing: auto;
      font-weight: 600;
      font-style: normal;
      font-variation-settings:
      "wdth" 600;
      color: #023C40;
      }
    .pw-box:focus {
      border-color: #023C40;
      background: #CCD8D8;
    }
    @media (max-width: 480px) {
      .card {
        border-radius: 19px;
        padding: 36px 8vw 24px 8vw;
      }
      h1 {
        font-size: 1.5em;
      }
      .subtext {
        font-size: 0.95em;
      }
      .pw-box {
        font-size: 1.5em;
      }
      .pw-box-container {
        gap: 7px;
      }
      .pw-box {
        width: 5vw;
        height: 9vw;
      }
    }
    .cf-turnstile {
      margin: 18px 0 20px 0;
      display: flex;
      justify-content: center;
      width: 100%;
    }
    .btn {
      background: #023C40;
      color: #fff;
      border: none;
      border-radius: 10px;
      font-size: 1.05em;
      font-weight: 600;
      padding: 14px 0;
      width: 100%;
      cursor: pointer;
      box-shadow: 0 2px 6px rgba(0,40,120,0.06);
      transition: background 0.19s;
      margin-top: 12px;
    }
    .btn:disabled {
      background: #CCD8D8;
      cursor: not-allowed;
      opacity: 0.7;
      box-shadow: none;
    }
    .btn:active,
    .btn:focus:not(:disabled) {
      background: #CCD8D8;
    }
    .alert {
      margin: 14px 0 0 0;
      color: {{ color }};
      min-height: 1.2em;
      font-size: 1em;
      font-weight: 600;
    }
    /* Hide sr-only (screen-reader only) content */
    .sr-only {
      position: absolute;
      left: -9999px;
      width: 1px;
      height: 1px;
      overflow: hidden;
    }
  </style>
  <script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
</head>
<body>
  <form method="POST" autocomplete="off" novalidate>
    <div class="card">     
      <div class="icon" aria-hidden="true">
        <svg xmlns="http://www.w3.org/2000/svg" height="24px" viewBox="0 -960 960 960" width="24px" fill="#e3e3e3">
          <path d="M240-80q-33 0-56.5-23.5T160-160v-400q0-33 23.5-56.5T240-640h40v-80q0-83 58.5-141.5T480-920q83 0 141.5 58.5T680-720v80h40q33 0 56.5 23.5T800-560v400q0 33-23.5 56.5T720-80H240Zm0-80h480v-400H240v400Zm240-120q33 0 56.5-23.5T560-360q0-33-23.5-56.5T480-440q-33 0-56.5 23.5T400-360q0 33 23.5 56.5T480-280ZM360-640h240v-80q0-50-35-85t-85-35q-50 0-85 35t-35 85v80ZM240-160v-400 400Z"/>
        </svg>
      </div>
      <h1>Easy peasy</h1>
        <div class="subtext">
            Enter 6-digit code to unlock door 
            <img src="https://em-content.zobj.net/source/apple/419/door_1f6aa.png" 
            alt="door" 
            style="height: 1em; width: auto; vertical-align: text-bottom;">
        </div>
      <div class="input-row">
        <div class="pw-box-container" role="group" aria-label="6-digit code">
          <input type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1" class="pw-box" id="password-box-0" name="pw0" autocomplete="off" onkeypress="return isNumberKey(event)" aria-label="Digit 1" required />
          <input type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1" class="pw-box" id="password-box-1" name="pw1" autocomplete="off" onkeypress="return isNumberKey(event)" aria-label="Digit 2" required />
          <input type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1" class="pw-box" id="password-box-2" name="pw2" autocomplete="off" onkeypress="return isNumberKey(event)" aria-label="Digit 3" required />
          <input type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1" class="pw-box" id="password-box-3" name="pw3" autocomplete="off" onkeypress="return isNumberKey(event)" aria-label="Digit 4" required />
          <input type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1" class="pw-box" id="password-box-4" name="pw4" autocomplete="off" onkeypress="return isNumberKey(event)" aria-label="Digit 5" required />
          <input type="text" inputmode="numeric" pattern="[0-9]*" maxlength="1" class="pw-box" id="password-box-5" name="pw5" autocomplete="off" onkeypress="return isNumberKey(event)" aria-label="Digit 6" required />
          <input type="hidden" name="password" id="password" />
        </div>
      </div>
      <div id="password-help" class="sr-only">Password must be 6 numbers.</div>
      <div class="cf-turnstile"
          data-sitekey="{{ turnstile_site_key }}"
          data-theme="light"
          data-action="unlock-door"
          data-callback="onTurnstileSuccess"
          data-expired-callback="onTurnstileExpired">
      </div>
      <button type="submit" class="btn" id="submit-btn" disabled>Unlock</button>
      <div class="alert" role="alert" aria-live="polite" id="message">{{ message }}</div>
    </div>
    <script>
      // Turnstile state tracking
      let captchaPassed = false;
      const submitBtn = document.getElementById('submit-btn');
      const pwBoxes = Array.from(document.querySelectorAll('.pw-box'));
      const hiddenPassword = document.getElementById('password');

      function updateSubmitButton() {
        const passwordComplete = pwBoxes.every(box => box.value.length === 1);
        submitBtn.disabled = !(captchaPassed && passwordComplete);
      }

      function onTurnstileSuccess(token) {
        captchaPassed = true;
        updateSubmitButton();
      }

      function onTurnstileExpired() {
        captchaPassed = false;
        updateSubmitButton();
      }

      pwBoxes.forEach((box, idx) => {
        box.addEventListener('input', (e) => {
          const v = e.target.value.replace(/[^0-9]/, '');
          if (v.length) {
            box.value = v;
            if (idx < pwBoxes.length - 1) pwBoxes[idx + 1].focus();
          }
          updateHiddenPassword();
          updateSubmitButton();
        });
        box.addEventListener('keydown', (e) => {
          if (e.key === 'Backspace' && !box.value && idx > 0) {
            pwBoxes[idx - 1].focus();
          }
          if (e.key === 'ArrowLeft' && idx > 0) pwBoxes[idx - 1].focus();
          if (e.key === 'ArrowRight' && idx < pwBoxes.length - 1) pwBoxes[idx + 1].focus();
        });
        box.addEventListener('paste', (e) => {
          const paste = (e.clipboardData || window.clipboardData).getData('text');
          if (/^\\d{6}$/.test(paste)) {
            for (let i = 0; i < 6; i++) {
              pwBoxes[i].value = paste[i];
            }
            pwBoxes[5].focus();
            updateHiddenPassword();
            updateSubmitButton();
            e.preventDefault();
          }
        });
      });

      function updateHiddenPassword() {
        hiddenPassword.value = pwBoxes.map(b => b.value).join('');
      }

      function isNumberKey(evt) {
        var charCode = (evt.which) ? evt.which : evt.keyCode;
        if (charCode > 31 && (charCode < 48 || charCode > 57))
          return false;
        return true;
      }
    </script>
  </form>
</body>
</html>
"""

def run_interactive_setup():
    """
    Run an interactive prompt *on the current terminal* to create a 6-digit password
    and print a copy-pasteable WEBAPP_PASSWORD_HASH=... line.
    """
    if not sys.stdin.isatty() and not os.path.exists("/dev/tty"):
        print("\nERROR: No interactive terminal detected.\n"
              "Open the container Console in Unraid or use:\n"
              "  docker exec -it <container> python app.py --setup\n", flush=True)
        sys.exit(2)

    print("\n=== Initial setup: generate WEBAPP_PASSWORD_HASH ===\n"
          "This runs once to create the hashed 6-digit code for the web app.\n", flush=True)

    while True:
        try:
            pw1 = getpass("Enter 6-digit numeric password: ")
        except Exception:
            print("\n(getpass failed — falling back to visible input)\n", flush=True)
            pw1 = input("Enter 6-digit numeric password (visible): ")

        if not re.fullmatch(r"\d{6}", pw1 or ""):
            print("❌ Invalid input: must be exactly 6 digits (0-9). Try again.\n", flush=True)
            continue

        try:
            pw2 = getpass("Confirm code: ")
        except Exception:
            pw2 = input("Confirm code (visible): ")

        if pw1 != pw2:
            print("❌ Codes do not match. Try again.\n", flush=True)
            continue

        hashed = generate_password_hash(pw1)
        print("\n✅ Generated password hash.\n", flush=True)
        print("Add this to your container environment variables (copy the entire RHS):\n", flush=True)
        print(f"WEBAPP_PASSWORD_HASH={hashed}\n", flush=True)
        print("Then re-start the container normally.\n", flush=True)
        sys.exit(0)

def create_app():
    app = Flask(__name__)
    # Load config securely from environment variables
    app.config['SECRET_KEY'] = os.environ.get("FLASK_SECRET_KEY", "default-secret-key")
    app.config['WEBHOOK_URL'] = os.environ.get("HOME_ASSISTANT_WEBHOOK_URL")
    app.config['PASSWORD_HASH'] = os.environ.get("WEBAPP_PASSWORD_HASH")
    app.config['TURNSTILE_SECRET_KEY'] = os.environ.get("CLOUDFLARE_TURNSTILE_SECRET_KEY")
    app.config['TURNSTILE_SITE_KEY'] = os.environ.get("CLOUDFLARE_TURNSTILE_SITE_KEY")

    if not app.config['WEBHOOK_URL'] or not app.config['PASSWORD_HASH']:
        app.logger.error("Configuration error: WEBHOOK_URL or PASSWORD_HASH not set")
        raise RuntimeError("Server configuration error")

    if not app.config['TURNSTILE_SECRET_KEY'] or not app.config['TURNSTILE_SITE_KEY']:
        app.logger.error("Cloudflare Turnstile keys are not set")
        raise RuntimeError("Captcha configuration error")

    # Track login attempts
    login_attempts = {}

    @app.route("/", methods=["GET", "POST"])
    def index():
        client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        attempts = login_attempts.get(client_ip, 0)

        if request.method == "POST":
            color = "#AB4E68"
            if attempts >= 5:
                session['message'] = "Too many failed attempts. Try later."
                session['color'] = color
                return redirect(url_for("index"))

            password = request.form.get("password", "")
            if not password:
                session['message'] = "Password required."
                session['color'] = color
                return redirect(url_for("index"))

            turnstile_token = request.form.get("cf-turnstile-response", "")
            try:
                captcha_resp = requests.post(
                    TURNSTILE_VERIFY_URL,
                    data={
                        'secret': app.config['TURNSTILE_SECRET_KEY'],
                        'response': turnstile_token,
                        'remoteip': client_ip
                    },
                    timeout=5
                )
                captcha_result = captcha_resp.json()
                if not captcha_result.get("success", False):
                    app.logger.warning(f"Captcha failed for IP {client_ip}: {captcha_result}")
                    session['message'] = "Captcha verification failed. Please try again."
                    session['color'] = color
                    return redirect(url_for("index"))
            except Exception:
                app.logger.error(f"Exception verifying CAPTCHA: {traceback.format_exc()}")
                session['message'] = "Captcha verification error."
                session['color'] = color
                return redirect(url_for("index"))

            app.logger.info(f"Unlock attempt from IP {client_ip}, password length: {len(password)}")

            if not check_password_hash(app.config['PASSWORD_HASH'], password):
                login_attempts[client_ip] = attempts + 1
                app.logger.warning(f"Failed unlock attempt from IP {client_ip}")
                session['message'] = "Incorrect password."
                session['color'] = color
                return redirect(url_for("index"))

            try:
                resp = requests.post(app.config['WEBHOOK_URL'], timeout=5)
                if resp.ok:
                    app.logger.info(f"Unlock webhook triggered successfully from IP {client_ip}")
                    login_attempts.pop(client_ip, None)
                    session['message'] = "Door unlock triggered!"
                    session['color'] = "#023C40"
                    return redirect(url_for("index"))
                else:
                    app.logger.error(f"Webhook call failed with status {resp.status_code} from IP {client_ip}")
                    session['message'] = "Failed to trigger unlock."
                    session['color'] = color
                    return redirect(url_for("index"))
            except Exception:
                app.logger.error(f"Exception while triggering webhook: {traceback.format_exc()}")
                session['message'] = "Internal server error."
                session['color'] = color
                return redirect(url_for("index"))

        message = session.pop('message', "")
        color = session.pop('color', "black")
        return render_template_string(HTML_FORM, message=message, color=color,
                                      turnstile_site_key=app.config['TURNSTILE_SITE_KEY']), 200

    return app

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Web app (use --setup to generate WEBAPP_PASSWORD_HASH).")
    parser.add_argument("--setup", action="store_true", help="Run interactive setup to generate WEBAPP_PASSWORD_HASH.")
    args = parser.parse_args()

    if args.setup:
        run_interactive_setup()

    if not os.environ.get("WEBAPP_PASSWORD_HASH"):
        print("\nERROR: No WEBAPP_PASSWORD_HASH found.\n"
              "Run the setup from inside this container:\n"
              "  python app.py --setup\n\n"
              "Or from the host:\n"
              "  docker exec -it <container> python app.py --setup\n", flush=True)
        print("Container will now stay alive so you can open the Console...", flush=True)
        while True:
            time.sleep(3600)

    app = create_app()
    app.run(host="0.0.0.0", port=5027)