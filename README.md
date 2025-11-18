# 🚀 Backend API — Cruise Management System

Questo repository contiene il **backend** dell’applicazione per la gestione delle crociere.
L’API è sviluppata con **FastAPI**, utilizza **SQLAlchemy** come ORM, modelli **Pydantic** per validazione, e supporta autenticazione **JWT**.
Il backend comunica con un database **PostgreSQL + PostGIS** e si interfaccia con il frontend tramite **NGINX**.

---

## 📦 Tecnologie principali

* **FastAPI** / **Uvicorn** — Web framework e server ASGI
* **SQLAlchemy** / **GeoAlchemy2** / **Shapely** — ORM e gestione dati geografici
* **Pydantic** — Validazione dati input/output
* **python-dotenv** — Gestione variabili d’ambiente
* **python-jose** / **passlib[bcrypt]** / **bcrypt** — Autenticazione e sicurezza password
* **dependency-injector** — Iniezione delle dipendenze
* **loguru** — Logging avanzato
* **psycopg2-binary** — Driver PostgreSQL
* **requests** — Chiamate HTTP
* **pytest** — Testing

---

## 🏛 Architettura del progetto

```
Routes → Services → Repository → Database
```

* **Routes:** Espongono gli endpoint REST e gestiscono la validazione con Pydantic
* **Services:** Contengono la logica di business e coordinano le operazioni tra repository
* **Repository:** Gestiscono le query al database tramite SQLAlchemy
* **Database:** Connessione centralizzata, gestione sessioni e creazione tabelle

---

## 📁 Struttura generale del backend

```
crew/
├── bin                      # Script eseguibili o utility per la CLI
├── compose-test.yml         # Docker Compose per ambiente di test
├── compose.yml              # Docker Compose principale (API + DB + NGINX)
├── coverage.xml             # Report di coverage dei test
├── database                 # Connessione DB, sessioni, creazione tabelle
├── Dockerfile               # Definizione immagine Docker per l’API
├── docs                     # Documentazione aggiuntiva del progetto
├── init.py                  # Permette al progetto di essere trattato come package Python
├── main.py                  # Entry point FastAPI
├── models                   # Modelli SQLAlchemy (tabelle DB)
├── nginx                    # Configurazione NGINX per reverse proxy
├── node_modules             # Dipendenze frontend (se integrate)
├── package.json             # Configurazione frontend / npm
├── package-lock.json        # Lock file npm
├── pycache                  # Cache Python
├── repository               # Gestione query CRUD verso il DB
├── requirements.txt         # Dipendenze Python
├── routes                   # Endpoints REST / API
├── schema                   # Modelli Pydantic per validazione input/output
├── script                   # Script vari (migrazioni, seed, utilities)
├── service                  # Logica di business, orchestrazione repository
├── sonar-project.properties # Configurazione SonarQube per analisi codice
├── storage                  # File statici e immagini (upload)
├── tests                    # Test unitari / integrazione
└── utility                  # JWT, hashing password,toker, funzioni ausiliarie
```

---

## 🔌 Gestione del Database

* Connessione centralizzata tramite **Database Manager**
* Supporta PostgreSQL e MySQL
* Sessioni gestite tramite **context manager**, con rollback automatico in caso di errori
* Creazione automatica delle tabelle dai modelli ORM
* Configurazione tramite file `.env`:

```
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=
DB_NAME=
SECRET_KEY=
```

Il database usato nel progetto è **PostgreSQL + PostGIS**, necessario per la gestione delle coordinate geografiche.

---

## 🧱 Modelli e Schema

* **Modelli SQLAlchemy** definiscono le tabelle del DB, inclusi UUID, campi `created_at`, `updated_at`, `is_enabled`
* **Modelli Pydantic** validano input/output delle API
* Le principali entità: `users`, `customers`, `ships`, `itineraries`, `cruises`, `cabins`, `reservations`, `destinations`, `places` e tabelle ponte N:N

---

## 🔁 Repository / Services / Routes

* **Repository:** gestione query CRUD
* **Services:** logica di business, validazioni, transazioni
* **Routes:** definizione endpoints REST, chiamata dei servizi e serializzazione delle risposte

---

## 🔐 Autenticazione

* Autenticazione tramite **JWT**
* Password memorizzate in **hash sicuro** (`bcrypt`)
* Rotte protette richiedono token `Bearer`

---

## 🌍 Docker e NGINX

Il progetto è containerizzato con **Docker Compose**:

* **DB:** PostgreSQL + PostGIS, inizializzato tramite script SQL
* **API:** backend FastAPI
* **NGINX:** reverse proxy per collegare backend e frontend

Avvio dei servizi:

```bash
docker compose up --build
```

Accesso all’API:

```
http://localhost/api/v0 #base path
http://localhost:8000/docs#/ # Swagger UI
```

---



## 🧪 Testing

Esecuzione test:

```bash
pytest
```


# Sommario dei test — directory `tests`

Questo file riepiloga, per ogni file nella cartella `tests`, lo scopo principale e i casi di test coperti (sintesi).

- tests/conftest.py — Fixture condivise e helper per test route e servizi (client FastAPI, diversi stati utente, fake data, hook pytest).
- tests/__init__.py — Inizializza il package dei test (solitamente vuoto).
- tests/test_auth_route.py — Test endpoint autenticazione: login, refresh, logout, accesso a rotte protette; verifica codici e token.
- tests/test_auth_service.py — Unit test per autenticazione: JWT, hashing password, login flow ed errori.
- tests/test_cabin_route.py — Route cabine: elenco, dettaglio, filtri, CRUD con controlli di autorizzazione e validazione.
- tests/test_cabin_service.py — CabinService: CRUD cabine, disponibilità, filtraggio, validazioni e repository.
- tests/test_cruise_routes.py — Route cruise: summary, dettaglio, filtered_cabins, stat, depArr; auth, validazione e error handling.
- tests/test_cruise_service.py — CruiseService: dettagli/sommario crociere, ricerca filtrata, dep/arr, gestione immagini; casi successi e errori.
- tests/test_customer_route.py — Route clienti: CRUD, ricerca, accesso protetto e validazione payload.
- tests/test_customer_service.py — CustomerService: CRUD clienti, relazioni (prenotazioni), validazioni.
- tests/test_destination_routes.py — Route destinazioni: elenchi, dettaglio, aggiunta/rimozione e autorizzazione.
- tests/test_itinerary_routes.py — Route itinerari: filtraggio, itinerari con destinazioni, summary, rimozioni; validazione e auth.
- tests/test_itinerary_service.py — ItineraryService: CRUD itinerari, gestione destinazioni e logica di business.
- tests/test_place_route.py — Route luoghi: list/search/detail; parametri geospaziali e validazione.
- tests/test_place_service.py — PlaceService: CRUD luoghi, query geografiche e validazione.
- tests/test_reservation_route.py — Route prenotazioni: summary, dettaglio, filtro; auth, validazione e response handling.
- tests/test_reservation_service.py — ReservationService: riepiloghi, filtri, dettagli e logiche marketing/listing.
- tests/test_ship_routes.py — Route navi: elenco, dettaglio, CRUD e statistiche; autorizzazioni.
- tests/test_ship_service.py — ShipService: CRUD navi, validazioni e repository.
- tests/test_user_route.py — Route utenti: registrazione, login, profilo; validazione e autorizzazione.
- tests/test_user_service.py — UserService: creazione/recupero utenti, hashing, ruoli e gestione errori.
- tests/test_utilities.py — Test delle utility globali: helper, JWT/hash e conversioni.

