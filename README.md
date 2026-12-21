# pesa-server

Self-hosted energy management backend for Pesa hubs, telemetry, scheduling and flexibility services.

**Arenduse algseis.** [Tööjärg](STATUS.md) · [Agendi juhised](AGENTS.md)

## Esimene kohalik kontroll

Käivita repo juures.

```sh
python3 tools/contract.py
python3 -m unittest discover -s tests -v
python3 -m app.monitor
docker compose config --quiet
```

## Kohalik API

Arvutitestid vajavad ainult Pythonit, Compose’i kontroll Docker Compose’i. Käivita API käsuga `docker compose up --build api`. Ava teises terminalis `curl -i http://127.0.0.1:8000/health/live` (200) ja `curl -i http://127.0.0.1:8000/health/ready` (503). Lõpeta käsuga `docker compose down`.

503 on ootuspärane, kuni PostgreSQL ja broker on liidestatud. Offline-näide kuvab 1200 W eksporti fikseeritud testkaadri põhjal. See ei hinda päris sõnumi kellaaega ega anna juhtimisluba. [Serveri arendusplaan](docs/server.md) kirjeldab sihtseisu.

## Esimene ülesanne Codexile või Claude Code’ile

> Loe AGENTS.md ja STATUS.md. Teosta järgmine töö failides ja käivita testid. S0a · Käivita API, lisa lokaalne PostgreSQL, Alembicu esimene migratsioon ja püsivustest. Säilita 503 kuni kõigi sõltuvuste kontrollini. Ära ava avalikke porte. Uuenda tööjärge. Kirjelda piiranguid ning ära tee push’i.

## Sõnumileping

[MQTT](contract/protocols/mqtt.md) ning [HTTPS](contract/protocols/https.md) on pesa-specs versioonitud koopia. Kontrolli kinnitatud tagi ja kopeeri puhta versiooni VERSION, SHA256SUMS, protocols, schemas, examples kataloogi contract/. Eemalda aegunud koopiad. Uuenda contract.lock käsuga `shasum -a 256 contract/SHA256SUMS | cut -d " " -f 1 > contract.lock`. Käivita testid ja kontrolli PR-is muudatusi. Lokaalne räsi kontrollib koopia sidusust, mitte kaugserveri viimast versiooni.
