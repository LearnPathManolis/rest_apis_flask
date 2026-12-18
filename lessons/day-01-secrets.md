# Day 1: Secrets (one full day, about 7 hours)

Built on your `python_rest_api` app. Work on a new branch: `git switch -c secrets-day`.

**Where you are now (checked 18 Dec):** Flask + Flask-SQLAlchemy, a `users` table in SQLite, GET/PATCH/DELETE on `/users/<id>`, POST on `/create-user`, a small HTML page that fetches `/users`. There are no secrets yet: the database URL and `debug=True` are hardcoded in `rest_api.py`, there's no `.env`, and no external API is called. Good starting point. Today every secret-related topic becomes a real change in this app.

**How to do each block:** watch or read the theory → write 3 to 5 lines in `lessons/notes-secrets.md` in your own words → do the exercises by hand (ask Claude questions, but type the code yourself) → commit with a clear message.

---

## Warm-up (15 min): two bugs I noticed in your app

- [ ] **PATCH returns `jsonify(user)`.** A SQLAlchemy object can't be turned into JSON, so a PATCH request will crash with a 500. Change it to `jsonify(user.to_dict())`. Test it in Postman.
- [ ] **`requirements.txt` doesn't match what you run.** It pins Werkzeug 1.0.1 and Jinja2 2.11, which don't work with Flask 3.0. Run `pip freeze > requirements.txt` inside your venv so the file matches reality. (Someone cloning your repo would otherwise get a broken install.)
- [ ] I left an empty file called `.write_test` in the folder while checking access. Please delete it. Sorry about that.

---

## Block 1 (9:00 to 10:30): Environment variables and .env

**Theory**

- A *secret* is anything that gives access: API keys, database passwords, tokens, signing keys (like Flask's `SECRET_KEY`).
- *Config* is anything that changes between environments (your laptop, a test server, production): database URL, debug mode, API URLs.
- The **12-factor rule**: config and secrets live in the **environment**, never in the code. The same code runs everywhere, and only the environment changes.
- `.env` is just a text file with `KEY=value` lines. `python-dotenv` loads it into `os.environ` when the app starts, so you get env vars locally without typing them every time.
- `.env` is **never committed**. You commit `.env.example` instead, with the same keys and fake values, so other people know what to set.
- **Fail fast:** if a required secret is missing, the app should refuse to start with a clear error, not run with a default like `"dev"`.
- Why `debug=True` is dangerous in production: Flask's debugger lets anyone who sees an error page run Python code on your server.

**Watch / read (pick one video, then the two pages)**

- Video: [Using Python Dotenv to Manage Environment Variables](https://www.youtube.com/watch?v=ryVzkQAtpKQ) or [Manage Environment Variables in Python (The Easy Way)](https://www.youtube.com/watch?v=vU8Toal5b1A). (Found by search, I haven't watched them. If the first is bad, switch after 3 minutes.)
- Read: [The Twelve-Factor App: III. Config](https://12factor.net/config) (5 min).
- Read: [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html), sections 1 and 2 (20 min).

**Exercises**

- [ ] **1. Move config out of the code.** `pip install python-dotenv`. Create a `config.py` that loads `.env` and reads `DATABASE_URL`, `FLASK_DEBUG` and `SECRET_KEY` from `os.environ`. `rest_api.py` uses `config.py` and has no hardcoded values left.
- [ ] **2. Fail fast.** If `SECRET_KEY` is missing, the app stops with `RuntimeError("SECRET_KEY is not set")`. Test: rename `.env`, start the app, see the error.
- [ ] **3. Generate a real secret.** `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Put it in `.env`. Write in your notes why `"mysecret123"` is bad.
- [ ] **4. Protect `.env`.** Add `.env` to `.gitignore`, then prove it: `git check-ignore -v .env` must print the rule. Commit a `.env.example` with fake values.
- [ ] **5. See what SECRET_KEY actually does.** Add a route `/visit` that counts visits in `session["visits"]`. Open it a few times in the browser. Then change `SECRET_KEY` and restart: the counter resets, because the old cookie's signature is no longer valid. Look at the cookie in DevTools (Application → Cookies) and note that you can read the data but can't change it without the key.

**Done when:** `grep -n "sqlite\|debug=True" rest_api.py` finds nothing, and the app won't start without `.env`.

---

## Block 2 (10:45 to 12:00): Call APIs from the server, no keys in the frontend

**Theory**

- Everything sent to the browser is public: HTML, JavaScript, network responses. Anyone can open DevTools and read it. "Hidden" keys in frontend code are not hidden.
- The pattern: **browser → your backend → third-party API**. The browser calls your route, and your server adds the key and calls GitHub, OpenAI, Stripe and so on. The key never leaves the server.
- Your backend also decides **what to return**: only the fields the page needs, never the raw response if it contains private data.
- Frameworks make this easy to get wrong: in Next.js, any env var starting with `NEXT_PUBLIC_` is shipped to the browser. In Vite, it's `VITE_`. Remember this for later.

**Watch**

- [Never Hardcode API Keys](https://www.youtube.com/watch?v=tbl6sRVBEU4) (found by search, not watched).

**Exercises**

- [ ] **6. A server-side API call.** Create a GitHub **fine-grained personal access token** (GitHub → Settings → Developer settings → Fine-grained tokens), with **public repositories read-only** and an expiry of 7 days. Put it in `.env` as `GITHUB_TOKEN`. Add a route `GET /api/github/repos/<username>` that calls `https://api.github.com/users/<username>/repos` with `Authorization: Bearer <token>` (use `requests`), and returns only `[{"name", "stars", "url"}]`. Add a button to `index.html` that calls your route.
- [ ] **7. Do it wrong on purpose, then find the leak.** On a throwaway branch, put a *fake* key in `index.html` (`const API_KEY = "sk-fake-123"`). Open the page and find the key in DevTools: Sources tab, then the Network tab. Write in your notes how long it took you. Delete the branch.
- [ ] **8. Handle the API failing.** Set a timeout (`timeout=5`) on the request. If GitHub returns an error or times out, your route returns a clean `502` with `{"error": "upstream failed"}`, and never the token or the raw error text. Test by putting a wrong token in `.env`.

**Done when:** the page shows the repos, and searching all your frontend files for the token finds nothing.

---

## Lunch (12:00 to 12:45)

---

## Block 3 (12:45 to 14:00): Least privilege and key rotation

**Theory**

- **Least privilege:** every key gets the smallest permissions that still work. A read-only token can't be used to delete anything if it leaks. Use a separate key per environment (dev, prod) and per service.
- Ask three questions for every key: What can it do? Where does it live? How fast can I replace it?
- **Key rotation:** replacing a key with a new one, regularly and right away after a possible leak. The safe order is: create new → deploy new → check it works → revoke old.
- **Zero-downtime rotation** for keys *you* check (like an API key clients send you): accept both the current and the previous key for a short time, so clients can switch without breaking.
- Compare secrets with `hmac.compare_digest`, not `==`, so attackers can't guess a key byte by byte from response times (timing attacks).

**Exercises**

- [ ] **9. Prove least privilege.** With your read-only GitHub token, try a write call from Python: create an issue on one of your own repos (`POST /repos/<you>/<repo>/issues`). You should get 403 or 404. Write the token's exact permissions in your notes.
- [ ] **10. Protect your own write routes with an API key.** PATCH and DELETE on `/users/<id>` now need a header `X-API-Key`. The valid keys come from `API_KEYS` in `.env` as a comma-separated list. Check with `hmac.compare_digest`. Missing or wrong key → `401`. Test both in Postman.
- [ ] **11. Rotation drill, timed.** Generate a new API key and add it to `API_KEYS` next to the old one, restart, and switch Postman to the new key. Then remove the old one and restart again. Do the same for the GitHub token: create a new one, swap it in `.env`, restart, check, revoke the old one on GitHub. Time the whole thing. The goal is under 5 minutes.

**Done when:** you have a written 4-step rotation checklist in your notes that you actually followed.

---

## Block 4 (14:15 to 15:30): Leaks in git history and secret scanning

**Theory**

- Deleting a secret in a new commit **doesn't remove it**. It's still in the history, and anyone who clones the repo can see it with `git log -p`.
- Bots scan public GitHub for keys within minutes of a push. Treat any pushed secret as stolen.
- The fix order matters: **1. rotate/revoke the key** (this is what actually protects you), 2. then clean the history (`git filter-repo` or BFG), 3. force-push, 4. ask collaborators to re-clone.
- **Secret scanning** catches leaks before they happen: gitleaks as a pre-commit hook locally, gitleaks in CI, and GitHub's own secret scanning and push protection (blocks a push that contains a known key format).

**Watch**

- [Leaked API Keys? Find Secrets in GitHub (Free Security Tool)](https://www.youtube.com/watch?v=CpiOAHxJb6w) or [Fix Leaked Secrets on GitHub Before Hackers Find Them](https://www.youtube.com/watch?v=Rrs-CAolDKY) (found by search, not watched).

**Exercises**

- [ ] **12. Leak and recover, in a throwaway repo (not this one).** `mkdir leak-lab && cd leak-lab && git init`. Commit a file with AWS's official fake example key: `AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE`. In the next commit, delete the line. Run `git log -p` and find the key in the history anyway.
- [ ] **13. Scan it.** Install [gitleaks](https://github.com/gitleaks/gitleaks) (on Windows: download the release, or `winget install gitleaks`). Run `gitleaks git .` in leak-lab. It should find the key in the old commit.
- [ ] **14. Clean the history.** `pip install git-filter-repo`, then remove the secret from all commits (`git filter-repo --replace-text` with a file containing the key). Run `git log -p` and `gitleaks git .` again: both clean. Write the 4-step fix order in your notes.
- [ ] **15. Scan all your real repos.** Run `gitleaks git .` in python_rest_api, unclawned-local, felo-extension and anything else you've pushed. If it finds a real key: rotate it first, then clean.
- [ ] **16. Block future leaks.** Add a pre-commit hook that runs gitleaks (the [pre-commit](https://pre-commit.com/) framework is easiest). Try to commit a fake key and watch it get blocked. On GitHub, turn on secret scanning and push protection for your repo (Settings → Code security).

**Done when:** gitleaks is clean on every repo you own, and a commit with a key in it gets blocked on your laptop.

---

## Block 5 (15:30 to 16:00): Secrets managers

**Theory**

- `.env` files are fine on one laptop. In a team or in production, they get copied around in Slack, go out of date and have no audit log.
- A **secrets manager** is one source of truth: who can read which secret, a history of changes, rotation and injection into your app at runtime. Examples: Doppler and Infisical (simple, free tiers), AWS Secrets Manager / GCP Secret Manager (cloud), HashiCorp Vault (self-hosted, powerful), and platform env settings on Vercel, Railway and Cloudflare.
- CI has its own: GitHub Actions secrets, which are masked in logs.

**Watch**

- [Secrets Management Explained: Stop Hardcoding API Keys & Passwords!](https://www.youtube.com/watch?v=VsSEsFu7NCU) (found by search, not watched).

**Exercises**

- [ ] **17. Run your app from a secrets manager.** Make a free [Doppler](https://www.doppler.com/) (or Infisical) account and project, add your secrets, install the CLI and run `doppler run -- python rest_api.py`. Rename `.env` to prove the app now gets its secrets from Doppler. Note one thing that's better and one that's more annoying than `.env`.

---

## Block 6 (16:15 to 17:30): Webhook signatures

**Theory**

- A **webhook** is another service calling *your* URL when something happens (GitHub on a push, Stripe on a payment). Your endpoint is public, so anyone could send fake events to it.
- The fix is a **signature**: you and the sender share a secret. The sender computes `HMAC-SHA256(secret, raw_body)` and puts it in a header (GitHub uses `X-Hub-Signature-256: sha256=<hex>`). You compute the same thing over the raw body you received and compare.
- If the body was changed or the secret is wrong, the signatures don't match → reject with 401.
- Details that matter: sign the **raw bytes**, not parsed JSON. Compare with `hmac.compare_digest`. Add a **timestamp** to the signed data and reject old ones, to stop replay attacks (Stripe does this). Respond `200` quickly and do slow work later.
- HMAC is not encryption: the body is still readable. It proves *who* sent it and that nobody changed it.

**Watch / read**

- Video: [Implementing Signature Verification for Webhooks (GitHub HMAC verification)](https://www.youtube.com/watch?v=I2ZYUulreI4) or [Cryptography Basics: HMAC Validation](https://www.youtube.com/watch?v=gmdb6ElJQTo) (found by search, not watched).
- Read: [GitHub docs: Validating webhook deliveries](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries).

**Exercises**

- [ ] **18. Build the receiver.** Add `POST /webhooks/github` to your app. Read `request.get_data()` (raw bytes), compute `hmac.new(WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()`, compare it with the `X-Hub-Signature-256` header using `hmac.compare_digest`. Valid → log the event and return 200. Invalid or missing → 401.
- [ ] **19. Build the sender.** Write `send_webhook.py` that signs a JSON payload with the same secret and POSTs it to your app. Test 3 cases: correct signature (200), body changed after signing (401), wrong secret (401).
- [ ] **20. Stop replays.** Add a `X-Timestamp` header that's included in the signed data (`f"{timestamp}.{body}"`). Reject requests older than 5 minutes. Test by sending an old timestamp.

**Cool bonus (if you have energy):** connect a real GitHub webhook to your local app using [smee.io](https://smee.io/) as a relay, push a commit and watch your endpoint verify GitHub's real signature.

---

## End of day (20 min): prove you learned it

- [ ] Ask Claude: *"Interview me on secrets management like a startup engineer would. 8 questions, one at a time, then grade me."* Redo the ones you miss tomorrow morning.
- [ ] Add a **Security** section to your README: where secrets live, how to set up `.env` from `.env.example`, how webhooks are verified, how to rotate keys.
- [ ] Merge `secrets-day` into main and push. Run gitleaks one last time before pushing.
- [ ] Tick "Master Secrets" in the curriculum (module B5, Secrets half).
- [ ] Optional LinkedIn post: *"I leaked a (fake) AWS key on purpose, deleted it, and it was still in my git history. Here's the 4-step fix."*

**Quiz yourself without notes:**

1. Why isn't deleting a secret in a new commit enough?
2. What's the first thing you do when a key leaks?
3. Why can't you hide an API key in frontend JavaScript?
4. What does Flask's `SECRET_KEY` protect?
5. Why use `hmac.compare_digest` instead of `==`?
6. What does HMAC prove, and what doesn't it protect?
7. What's a replay attack, and how does a timestamp stop it?
8. Give an example of least privilege for a database user.
9. How do you rotate a key without downtime?
10. When is a `.env` file fine, and when do you need a secrets manager?

**Next lesson:** the other half of B5 (encryption: hashing vs encryption, AES-GCM for storing API keys in the database, TLS), or B1 networking if you'd rather go in order. Say which and I'll check this repo again before writing it.
