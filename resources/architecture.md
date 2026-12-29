# Architecture

How my app is built, why I built it like this, and how I can use the same design for a new website.
The commands and the long explanations are in [README.txt](../README.txt).

**Status (December 2026): in development.** It runs only on my computer and it isn't ready to go online. What is missing is in [Dev and production](#7-dev-and-production).

1. [The big picture](#1-the-big-picture)
2. [What happens in a request](#2-what-happens-in-a-request)
3. [Folders](#3-folders)
4. [API routes](#4-api-routes)
5. [Database](#5-database)
6. [Security](#6-security)
7. [Dev and production](#7-dev-and-production)
8. [Why I chose this](#8-why-i-chose-this)
9. [Is the code easy to read?](#9-is-the-code-easy-to-read)
10. [Framework for a new website](#10-framework-for-a-new-website)

---

## 1. The big picture

```
                 browser
                    |
                    |  https (8443). http (8080) only redirects to https
                    v
          +-------------------+
          |       NGINX       |   the only door
          +-------------------+
             |             |
          /  |             |  /api/
             v             v
       +-----------+   +--------------------+
       | frontend/ |   |  FLASK (the api)   | <--- keys from Doppler
       | html, js  |   |  127.0.0.1:5000    |
       +-----------+   +--------------------+
                          |              |
                          v              v
                    +-----------+   +------------+
                    |  SQLite   |   | GitHub API |
                    |  user.db  |   +------------+
                    +-----------+
                          |
                          v
                  backups/ (locked copies)
```

On my computer the webhook sender is a script, and it calls Flask directly. Online, webhooks would also come through Nginx.

| Part | Its only job | It must not |
|---|---|---|
| **Browser page** | show things and call the API | hold secrets, everyone can read its code |
| **Nginx** | https, show the page, send `/api/` to Flask | have app logic |
| **Flask** | check the request, do the work, answer with JSON | be reachable from outside directly |
| **SQLite** | save the data | have readable emails or tokens |
| **Doppler** | keep the keys and give them to the app at the start | be replaced by keys in the code |

**The main rule:** every part does one job, and nobody trusts what comes from outside until it is checked.

---

## 2. What happens in a request

**Get a user**
```
browser -> Nginx            opens https, writes the visitor's real ip in a header
        -> ProxyFix         puts that ip in request.remote_addr
        -> require_api_key  wrong key? 401
        -> route            bad id? 400. no user? 404
        -> database         reads the locked email
        -> crypto.py        opens the email
        -> browser          JSON
```

**Save a GitHub token and use it**
```
PUT token -> check the key and the format -> lock it with AES-GCM and the label
             user:<id>:github -> save it with the last 4 characters
GET repos -> open the token (only the right label works) -> ask GitHub
             -> send back only names and links, never the token
```

**A signed webhook (v2)**
```
sender signs "time.message" with the private key
  -> less than 5 minutes away?   no  -> 401
  -> signature right?            no  -> 401
  -> id already saved?           yes -> 200 "duplicate", nothing is counted twice
  -> save the id                 200
```

---

## 3. Folders

| Folder | What is inside |
|---|---|
| `frontend/` | the webpage: `index.html`, `app.js`, `config.js` (only public values) |
| `backend/api/` | the Flask app |
| `backend/scripts/` | backup and restore |
| `backend/instance/` | the database. Not in git |
| `backend/keys/` | webhook keys. Only the public one goes to git |
| `certs/` | the https certificate and its key. Not in git |
| `backups/` | locked backups. Not in git |
| `postman/` | the API tests |
| `resources/` | this file, images and lessons |
| `crypto-lab/`, `net-lab/`, `leak-lab/` | practice. The app doesn't import them, but `crypto-lab` also has `make_keys.py` and `make_cert.py`, which make files the app and Nginx need |

`backend/keys/`, `certs/` and `backups/` appear after I run their scripts.

**The files in `backend/api/`**

| File | Its job |
|---|---|
| `rest_api.py` | starts the app and has all the routes |
| `config.py` | reads all the settings and stops the app if an important one is missing or wrong |
| `auth.py` | `@require_api_key` |
| `database.py` | the tables |
| `crypto.py` | the only place that locks and opens emails and tokens |
| `rotate_emails.py` | locks all emails again with a new key |
| `send_webhook.py`, `send_webhook_signed.py` | play the payment company, for tests |

---

## 4. API routes

All of them start with `/api/v1`. If I change something big later, I can make `/api/v2` and the old one keeps working.

| Method | Route | What it does | Protection |
|---|---|---|---|
| GET | `/users` | all user names | **none** |
| POST | `/users` | new user | **none** |
| GET, PATCH, DELETE | `/users/<user_id>` | see, change or delete a user | API key |
| PUT, GET | `/users/<user_id>/integrations/github` | save a token, or see its last 4 characters | API key |
| GET | `/users/<user_id>/github/repos` | repos, with the user's own token | API key |
| GET | `/github/repos/<username>` | public repos, with my token | **none** |
| POST | `/repos/Manolis8/<repo>/issues` | makes an issue, with my token | **none** |
| GET, POST | `/visits` | see or count visits | none |
| GET | `/whoami` | the ip Flask sees | **none**, remove it |
| POST | `/webhooks/payments` | old webhook | shared secret (HMAC) |
| POST | `/webhooks/payments-v2` | new webhook | signature (Ed25519) |

**Status codes I use**

| Code | Meaning |
|---|---|
| 200 / 201 | okay / created |
| 400 | the request is wrong |
| 401 | wrong or missing key or signature |
| 404 / 405 | doesn't exist / method not allowed |
| 409 | the email already exists |
| 500 | a saved token can't be opened |
| 502 | GitHub didn't answer or gave an error |

---

## 5. Database

| Table | What it saves | Important |
|---|---|---|
| `users` | name, `email_encrypted`, `email_lookup` | the lookup is a hash and it is unique, so I can find duplicates without reading emails |
| `user_integrations` | `token_encrypted`, `last4` | one token per user and provider |
| `webhook_events` | event ids | the id is unique, so a repeat is noticed |
| `visitors` | number of visits | |

- Uniqueness is checked by **the database**, not only by my code. Two requests at the same moment can't both win.
- Deleting a user also deletes their tokens, because SQLite can give the same id to a new user.

---

## 6. Security

### Which tool for what

| I want to... | I use | In my app |
|---|---|---|
| read it again later | encryption | emails (Fernet), GitHub tokens (AES-GCM) |
| only compare it | a hash with a secret (HMAC) | `email_lookup` |
| save a password | a slow hash (Argon2) | not built yet |
| know who sent it, between two sides | HMAC | old webhook |
| know who sent it, and many can check | a signature | webhook v2 |
| hide it on the way | TLS | https in Nginx |

### Keys

| Key | What it does | Where it is |
|---|---|---|
| `SECRET_KEY` | the API key. Can be two: `OLD,NEW` | Doppler |
| `EMAIL_ENC_KEY` | locks emails. Can be two: `NEW,OLD`, the first one locks | Doppler |
| `EMAIL_PEPPER` | the secret in `email_lookup`. Hard to change, every hash has to be made again | Doppler |
| `TOKEN_ENC_KEY` | locks GitHub tokens. Only one key, so I can't rotate it yet | Doppler |
| `BACKUP_ENC_KEY` | locks backups | Doppler and my password manager |
| `WEBHOOK_SECRET` | old webhook | Doppler |
| `GITHUB_TOKEN` | my own GitHub token | Doppler |
| `sender_private.pem` | signs webhooks | `backend/keys/`, not in git. In real life only the sender has it |
| `key.pem` | the https key | `certs/`, not in git. Only Nginx uses it |

**The rule:** one key for one job. If one leaks, the others are still safe.

### What is protected

| Problem | What stops it |
|---|---|
| stolen database or backup | emails and tokens are locked, backups are locked completely, the keys are somewhere else |
| a token copied to another user | the label in AES-GCM |
| fake, changed or repeated webhook | signature, time and event id |
| someone reading or changing my traffic | https and HSTS |
| a fake server | the certificate |
| a fake ip | ProxyFix trusts only Nginx, and Flask listens only on 127.0.0.1 |
| other websites reading my API | CORS allows only my addresses |
| SQL injection | SQLAlchemy sends the values separately, I never build SQL text |
| secrets in git | Doppler, `.gitignore`, and Gitleaks before every commit |

**User names are not encrypted.** Someone with the database can read them.

### What is still open

| How bad | Problem | Fix |
|---|---|---|
| **High** | `debug=True`: the error page can let someone run code | turn it off, use a real server |
| **High** | no login: one API key can see and change every user | login, and each user sees only their own data |
| **High** | the issues route is open and uses my GitHub token | ask for the key |
| **High** | `GET` and `POST /users` are open | ask for the key |
| **Medium** | no limit on requests | rate limit in Nginx |
| **Medium** | `/github/repos/<username>` is open, so others can use up my GitHub limit | rate limit |
| **Medium** | the old webhook still works | turn it off, keep v2 |
| **Medium** | the webhook prints the whole event in the log | log only the id |
| **Medium** | backups are only on my laptop, and I run them by hand | a copy somewhere else, and run it every day |
| **Low** | `/whoami` is open | remove it |
| **Low** | `PATCH` doesn't check the name, so a wrong one can give a 500 | check it like `POST` does |

---

## 7. Dev and production

| | Now (dev) | Online (production) |
|---|---|---|
| **Where** | my computer | a server, for example a VM |
| **Address** | `myapi.test:8443`, from my hosts file | a real domain, on port 443 |
| **Certificate** | my own, or mkcert | Let's Encrypt, renews by itself |
| **HSTS** | 5 minutes | longer, step by step, up to a year |
| **Runs Flask** | `app.run(debug=True)` | Gunicorn, debug off, starts again by itself |
| **Database** | SQLite, one file | Postgres |
| **Table changes** | `db.create_all()`, only makes new tables | migrations (Alembic) |
| **Keys** | Doppler `dev` | Doppler `prod`, with **different** keys |
| **Backups** | by hand, same laptop | automatic, in another place |
| **Tests** | Postman, by hand | run by themselves before every deploy (CI) |
| **Problems** | I read the terminal | saved logs and alerts |

**Before I go online:**
- [ ] debug off, and Gunicorn
- [ ] login, and every route checks who the user is
- [ ] the open routes from section 6 are closed
- [ ] rate limit
- [ ] old webhook and `/whoami` removed
- [ ] new keys only for production
- [ ] Postgres and migrations
- [ ] automatic backups in another place, and one restore tested
- [ ] logs and alerts, with no secrets inside
- [ ] the firewall opens only 80 and 443, and SSH only for me

---

## 8. Why I chose this

| Choice | Why | What it costs me |
|---|---|---|
| **One Flask app, no microservices** | simple, and I am one person | everything goes down together |
| **Frontend and API separate** | I can change one without the other, or add a mobile app | two things to run |
| **Nginx in front** | one address (no CORS problems), https in one place | one more thing to set up |
| **SQLite** | nothing to install | only one write at a time, so not good for many users |
| **Doppler** | no keys in files, easy to change them | I need it to start the app |
| **Encrypt fields, not only the disk** | a stolen database file still hides emails and tokens | I can't search inside emails, only for an exact one |
| **The app stops if a key is missing** | I see the mistake at the start, not when a user is waiting | it doesn't start until everything is right |
| **No KMS, no websockets** | I don't need them yet | I add them when I have a real reason |

---

## 9. Is the code easy to read?

**What is good**
- crypto, login check, settings and tables each have their own file
- `@require_api_key` above a route shows at once that it is protected
- both webhooks use the same `fresh_timestamp` and `save_event`, so the rules are written once
- comments say **why**, not only what

**What I should improve**

| Now | Better |
|---|---|
| `rest_api.py` has all the routes | one file per topic: `users.py`, `github.py`, `webhooks.py`, `visits.py` |
| `edit_and_see_users` does GET, PATCH and DELETE in one function | three small functions |
| some errors are text, some are JSON | always `{"error": "..."}` |
| `GET /users?name=` answers "Code red" | finish the search, or remove it |
| `requirements.txt` has packages the app doesn't use | one file for the app, one for dev tools |
| only Postman tests | also `pytest` for `crypto.py`, `auth.py` and the webhooks |

**My rules for readable code**
1. One file, one topic. One function, one job
2. A name says what it does: `find_github`, not `get_data`
3. Check the input first and return early. Then do the work
4. The same rule is written in one place only
5. Settings come from `config.py`, never from the middle of the code
6. Every error looks the same

---

## 10. Framework for a new website

### Step 1: answer these before writing code

| Question | What it decides |
|---|---|
| Who uses it, and what are the 3 most important things they do? | pages and routes |
| What data do I save? | tables |
| Which data would hurt someone if it leaked? | what I encrypt, or don't save at all |
| Who can see or change what? | login and permissions |
| Which other services do I call? Which ones call me? | integrations and webhooks |
| What if it is down for an hour, or I lose a day of data? | server and backups |

### Step 2: start with this

```
browser -> Nginx (https, rate limit) -> frontend
                                     -> API -> database -> locked backups
                                         ^
                                      secrets manager
```

### Step 3: folders

```
my-website/
  README.md              how to run it
  docs/architecture.md   a file like this one
  frontend/
  backend/
    app/
      __init__.py        makes the app
      config.py          settings, stops if one is missing
      auth.py            login and permissions
      crypto.py          only if I encrypt something
      models.py          tables
      routes/            one file per topic
      services/          calls to other apps (GitHub, payments)
    migrations/
    scripts/             backup, restore, key rotation
    tests/
    .env.example         names of the settings, fake values
  nginx/                 the config, without keys
```
Two things I do differently here than in this project: the Nginx config is **in the repo**, and the routes are split from the start.

### Step 4: build in this order

| # | What | Done when |
|---|---|---|
| 1 | git, `.gitignore`, Gitleaks, secrets manager | a fake key can't be committed |
| 2 | config that stops if something is missing | the app doesn't start without a key |
| 3 | tables and migrations | the data is still there after a restart |
| 4 | login and permissions | user 1 can't see user 2 |
| 5 | routes, with input checks | wrong input gives a 400, never a 500 |
| 6 | tests | they run with one command |
| 7 | frontend | it uses only the API |
| 8 | Nginx, https, rate limit | http redirects, and the app isn't reachable directly |
| 9 | backups | I restored one |
| 10 | logs, alerts, deploy | I notice a problem before the users do |

Login comes **early**. In this project I left it for later, and now many routes have to change.

### Step 5: check every new route

- [ ] Who can call it? Is it checked on the server?
- [ ] Can a user get the data of **another** user by changing the id?
- [ ] Is every input checked?
- [ ] Does the answer or the log show something secret?
- [ ] What if someone calls it 1000 times, or sends the same thing twice?
- [ ] What if the other service is down? (timeout and a clear error)

### Step 6: add big things only when I need them

| Add | When |
|---|---|
| Postgres | real users, or more than one app process that writes |
| Redis (cache) | the same slow thing is asked again and again |
| Background jobs | something takes more than a few seconds, like sending emails |
| WebSockets | both sides send messages all the time, like a chat |
| CDN | users far away, or big files |
| KMS | many users' tokens, or a customer or law asks for it |
| BFF (a backend for each frontend) | web and mobile need very different data |
| Microservices | many teams get in each other's way |

**The most important rule:** start simple, but do secrets, login and backups right from the first day. Those are the hardest to add later.
