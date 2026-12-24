# Sign in with Keycloak in Flask

| File | |
|---|---|
| `sign_in.py` | copy it as it is |
| `main.py` | has parts to add to yours |

## On Shipyard

1. Press **Use this template** on GitHub: it makes a repository of your own.
2. On Shipyard, make a project from it with the framework **Flask**. It works once it has its settings, in step 5.
3. Add the app in keyring, with the callback address `https://<the project's address>/auth/callback`.
4. Once it is approved, press **Show the secret** and **Copy all as .env** there.
5. Paste that into the project's **Variables** and save. `APP_URL` is Shipyard's to set.
6. Deploy again.

## Anywhere else

1. Put an HTTPS proxy in front that sends `X-Forwarded-Proto` to port 3000.
2. Add the app in keyring, with the callback address `https://<its address>/auth/callback`.
3. Install:

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

4. Save what **Copy all as .env** gives as `.env`, and start it:

```bash
dotenv run gunicorn --bind 0.0.0.0:3000 main:app
```

---

Made from keyring's own repository, which tests it: a change made here is overwritten, one in your copy is yours.
