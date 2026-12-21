# Kodune energiajuhtimine · 02 / Keskserver ja arendusplaan

**Spetsifikatsioon 0.1 · 21.12.2026 · Oma server · Prototüüp**

Serveri esimene ülesanne on näidata pesa-hub kontrolleri kaudu SOFAR HYD 6KTL-3PH mõõtmist ja tõendada ühe ajutise käsu kogu elutsüklit. Alusta simulaatoriga. Hiljem lisa ajakavad, Daikin EHVX08S18E9W, aku ja väline paindlikkusteenus. Sunly, Ignition ja agregaator on valikulised integratsioonid. Kontroller peab saama serveri asukohta ning usaldusjuurt vahetada kohapeal.

## 1. Käivitatav keskkond

Prototüübi valik on üks Linuxi VPS või kohalik server, Docker Compose, Python 3.12 ja FastAPI. Kontroller on C++17. Hoia äriloogika ja teenusepakkujate API-d teineteisest lahus. Alusta 2 vCPU, 4 GB mälu ja 40 GB kettaga, mõõda koormust enne laiendamist. See on arenduse lähtehinnang. Üks server on üks rikkepunkt.

| Teenus | Ülesanne | Võrk ja püsiv olek |
|---|---|---|
| caddy | HTTPS, seadme mTLS ja operaatori API eraldi hostinimed | Avalik 443. Edasta kontrollitud identiteet ainult sisemisse võrku |
| mosquitto | MQTT 5 ja sertifikaadipõhine ACL | Avalik 8883, keela anonüümne ja avalik 1883. Püsiv brokeri andmemaht |
| api | FastAPI, Pydantic, OpenAPI, kasutajaõigused | Ainult proxy kaudu. Ükski brauser ei saa MQTT võtmeid |
| worker | MQTT tarbija, ajastaja, käskude avaldaja, aegumised | Üks protsess MVP-s, sama koodipilt mis API-l |
| postgres | PostgreSQL, SQLAlchemy ja Alembic | 5432 ainult sisevõrgus. Püsimaht ja eraldi varundus |
| grafana | Labori trendid ja alarmid | Ligipääs VPN-i kaudu, ainult lugemisõigusega DB-konto |
| simulator | Võltskarp box_sim_01, testkell ja veasüst | Compose’i testprofiil, eraldi sertifikaat ja testobjekt |

### S0 tööjärjekord

Allpool on S0 sihtseis. Praegune Compose sisaldab ainult API-t. Kasuta alustuseks README käske.

1. Loo compose.yaml, deployment/mosquitto/, deployment/caddy/, app/, migrations/, tests/, simulator/ ja schemas/v1/. Kasuta fikseeritud versioone, sõltuvuste lukufaili ning näidisfaili .env.example ilma saladusteta.
2. Eralda avalik, teenuste ja andmebaasi võrk. Lisa tervisekontrollid, logide suuruse piirid ja automaatne taaskäivitus. Administreerimine ainult haldusvõrgust. Saladused paigalda failidena piiratud õigustega.
3. Rakenda allolevad käsud repo juurest pärast teenuste loomist. Lisa need CI-sse koos testsertifikaatidega. Teine käivitus peab säilitama olemasoleva seisu.

```sh
docker compose -f compose.yaml config --quiet
docker compose -f compose.yaml up -d postgres mosquitto
docker compose -f compose.yaml run --rm api alembic upgrade head
docker compose -f compose.yaml up -d
docker compose -f compose.yaml --profile test up -d simulator
docker compose -f compose.yaml run --rm api pytest -q
```

## 2. Identiteet, õigused ja kasutuselevõtt

- Paigaldaja loob saidi ning box_001 kirje. Seade loob võtmepaari kohapeal. Vii CSR füüsilise USB-kanali kaudu väljastajale. Kontrolli sidumist enne kliendisertifikaadi väljastamist. Kanna karpi kliendisertifikaat, serveri CA, DNS-nimed ja Wi-Fi seaded. CA privaatvõti hoia väljaspool rakenduskonteinerit.
- Määra seadme sertifikaadi CN täpselt device_id-ks. Väljastaja keelab vabalt valitud identiteedi. Broker nõuab sertifikaati ja kasutab kontrollitud CN-i kasutajanimena. HTTPS proxy eemaldab väljast saadetud identiteedipäised ning lisab kontrollitud identiteedi ise. API kontrollib registris sidumist ja tühistamist.
- Loo eraldi worker’i teenusekonto. Brokeri vaikimisi reegel keelab kõik. Genereeri lubatud teemad alloleva tabeli suundadest. Karp ei tohi tellida teise karbi teemasid ega avaldada oma command-teemale. Worker kontrollib enne salvestust ka payload’i ID-d.
- Operaatorid logivad sisse OIDC kaudu, administraatorile ja juhtijale nõua MFA-d. Viewer loeb oma saidi seisu, operator saab lubatud käske saata, installer registreerib seadme ning admin haldab rolle ja tühistamist. Kontrolli site_id õigust igal päringul.
- Alusta sertifikaadi uuendamist 30 päeva enne aegumist. Autendi CSR kehtiva sertifikaadiga, testi uut identiteeti, siis eemalda vana. Tühistamisel uuenda keelunimekirju mõlemal kanalil, katkesta aktiivne seanss ning keela järjekorras käsud. Testi ka sama identiteediga vana sertifikaati.
- Logi kasutaja, siht, põhjus, käsu ID ja tulemus. Ära logi võtmeid, paroole ega ligipääsutõendeid. Hoia test- ja päriskeskkonna CA-d eraldi.

## Andmesideleping

Vt [kohalikku versioonitud koopiat](../contract/protocols/mqtt.md). Muudatused tehakse pesa-specs repos.

## 3. HTTPS API v1

Seadme hostis on eesliide `/v1/me`. Server leiab seadme kliendisertifikaadist. Karp küsib konfiguratsiooni ja plaani käivitumisel, pärast sync-sõnumit ja kord 5 minuti jooksul juhusliku ±30 s nihkega. Kasuta ETag-i ja If-None-Match-i. 304 jätab kohaliku koopia jõusse kehtivusaja lõpuni. Piira vastus 16 KiB-ni ja plaan 96 lõiguni. Kontrolli skeemi, versiooni ja ajavahemikke enne atomaarset vahetust.

| Meetod ja tee | Sisu |
|---|---|
| GET /v1/me/config | rev, telemetry_s, lubatud asset_id-d ja kohalikest kitsamad piirid. Server ei saa anda kohalikku kirjutusluba |
| GET /v1/me/plan | rev, valid_until ja järjestatud intervals. Kattumine keelatud, vahemikud [start,end). Lüngas rakendub kohalik baasrežiim |
| GET /v1/me/firmware | Riistvaraprofiil, versioon, suurus, SHA-256, allkiri ja lubatud HTTPS-aadress. Uuendust ei rakendata juhtimise ajal |
| POST /v1/me/csr | Uuendus kehtiva identiteedi järgi. Tagasta sertifikaat ja ahel |
| POST /v1/me/report | Rakendatud config_rev, plan_rev, fw ja vea põhjus. Võrdle soovitud ning tegelikku seisu |

```json
{"rev":4,"valid_until":"2026-12-22T00:00:00Z","intervals":[{"start":"2026-12-21T10:00:00Z","end":"2026-12-21T10:15:00Z","mode":"self_consumption","reserve_soc_pct":30}]}
```

Operaatori hostis nõuavad kõik muutmised auditeeritavat kasutajat. Simulatsiooni käskudele keela pärisseadmed ka siis, kui ID sisestati käsitsi.

| Meetod ja tee | Käitumine |
|---|---|
| POST /v1/sites | Loo majapidamine, ajavöönd Europe/Tallinn, kohalikud piirid ja teenustes osalemise nõusolek vaikimisi false |
| POST /v1/sites/{site}/devices | Seo karp ja riistvaraversioon. Korduv ID teisel saidil annab 409 |
| GET /v1/devices/{id}/state | Tagasta viimased väärtused koos vanuse, kvaliteedi, online-oleku ja võimekustega |
| GET /v1/devices/{id}/telemetry?from=...&to=... | UTC ajavahemik, leheküljed kuni 1000 kirjet |
| PUT /v1/devices/{id}/plan | Kontrolli versiooni If-Match päisega ja teavita sync kaudu |
| POST /v1/devices/{id}/commands | Nõua Idempotency-Key päist, asset_id, kind, value, ttl_s ning reason. Tagasta 202 ja command_id |
| GET /v1/commands/{id} | Olekuajalugu, mõõdetud mõju ja vabastuse tulemus |
| POST /v1/commands/{id}/release | Loo kõrgema seq-ga release. Ära kustuta algset käsku |
| POST /v1/lab/activations | Ainult simulaatorile. Sisend baseline_import_w, delta_import_w, start, end |
| GET /health/live ja /health/ready | Protsessi elu ning sõltuvuste valmidus ilma siseandmeteta |

Käsu näidispäring simulaatorile, päis `Idempotency-Key: demo-001`.

```json
{"asset_id":"hyd_01","kind":"set_ac_limit_w","value":3000,"ttl_s":60,"reason":"Vabastuse kontroll katsestendil"}
```

Server lisab kellast ajad, registrist boot_id, autentimisest source ning tehingus seq ja command_id. Sama võti ja sisu tagastavad sama ID. Muutunud sisu annab 409. Kasuta 403 õiguse puudumisel, 409 konfliktis või aegunud seadmeoleku puhul, 422 vigase väärtuse ning 503 juhtimisteenuse puudumisel. 202 ei kinnita füüsilist rakendumist.

## 4. PostgreSQL ja käskude töötlus

Kasuta timestamptz välju, välisvõtmeid ning migreeritavat skeemi. Tabelite minimaalne koosseis on järgmine.

| Tabel | Põhiväljad ja piirangud |
|---|---|
| sites, memberships | site_id, timezone, limits_json, opt_in ning unikaalne (user_id, site_id, role) |
| devices, certificates | device_id PK, site_id, boot_id, fw, last_seen, disabled, next_seq. Sertifikaadil unikaalne serial, not_after ja revoked_at |
| assets | PK (device_id, asset_id), model, profile, capabilities_json, updated_at |
| telemetry | PK (device_id, boot_id, seq), measured_at, received_at, points JSONB. Indeks (device_id, received_at DESC) |
| availability | device_id, boot_id, ts, valid_until, up_w, down_w, duration_s, reason |
| configs, plans | PK (device_id, rev), body JSONB, valid_until, applied_at |
| commands | command_id PK, device_id, boot_id, seq, actor, idempotency_key, payload, state, deadline. Unikaalsed (device_id, boot_id, seq) ja (device_id, actor, idempotency_key) |
| command_events | PK (command_id, step), state, reason, actual_w, ts, received_at |
| outbox | command_id unikaalne, topic, body, attempts, next_try, published_at |
| activations | activation_id, site_id, baseline_w, delta_w, start_at, end_at, status. Seos osakäskudega |
| audit_log | actor, action, site_id, object_id, ts, result. Rakendusel ainult lisamisõigus |

1. Enne käsku kontrolli rolli, värsket heartbeat’i (kuni 90 s), aktiivset boot_id-d, kellaseisu ja vastavat värsket mõõtmist. LWT offline sulgeb juhtimise kohe. Juhtimise ajal nõua 1 s mõõtevoogu ja PCC puhul kuni 3 s vanust. Vabastusel ei nõuta PCC mõõtmist.
2. Lukusta seadmerida tehingus. Kontrolli konflikti, kasvata seq, salvesta samas tehingus käsk, audit ja outbox. Worker avaldab vaid kehtiva, sama boot_id-ga käsu. Vabastusele anna eelis ja tühista algse käsu saatmata kordused.
3. Kui ACK-i 3 s jooksul ei saabu, avalda sama sisu kuni kaks korda veel ainult kehtivusaja sees. MQTT PUBACK kinnitab transporti. Kui seadme ACK puudub, kuva unknown ja blokeeri kattuv käsk. Kontrolli olekut ja vajadusel saada vabastus.
4. Töötle ACK-id step järgi. Hiline accepted ei kirjuta applied olekut üle. Säilita hilinenud sündmus auditiks. Tähtaja möödumisel ilma vabastustõendita tõsta alarm. Serveri taaskäivitumisel kontrolli pooleliolevaid kirjeid enne outbox’i saatmist.
5. Algne säilituspoliitika on 30 päeva toorandmeid ja 12 kuud tunnikoondandmeid. Vaata kasutajaga üle enne pilooti. 5 s intervall tekitab 17 280 mõõtesõnumit päevas karbi kohta. Tee igal ööl krüpteeritud varukoopia eraldi asukohta ning testi igakuist taastamist puhtas keskkonnas.

## 5. Paindlikkuse simulatsioon ja mFRR

Välise teenuse adapter pakub meetodeid publish_availability, receive_activation, report_delivery ja cancel. Esimene teostus on MockProvider. Teenusepakkuja võtmeid ega turuprotokolli ei viida ESP-sse.

- Arvuta värske ja kasutaja lubatud paindlikkus. Üles tähendab impordi vähenemist, alla impordi suurenemist. Välista aegunud kirjed, reserveeritud võimsus ja sama hübriidinverteri topeltarvestus. Aku energiapiir vattides on kasutatav Wh × 3600 / kestus sekundites, arvestades kadusid ja võimsuspiire.
- Katse lähteväärtus on import 3200 W ja muutus −3000 W. Saada pcc ressursile set_grid_w väärtusega 200 W. Kui vaba ülesvõimsus on 2000 W, märgi 1000 W puudujääk. Ära kinnita täitmist kogu ulatuses.
- Prototüübis kasuta 60 s käsku. Pikemaks simulatsiooniks tee järjestikused lõigud alles pärast eelmise vabastuse kinnitamist. Mõõda lõikudevaheline katkestus. Katkematu turujuhtimine vajab eraldi testitud uuendamislepingut.
- Salvesta baas, siht, mõõdetud PCC, viide, viga ja andmelüngad. Näiteks 350 W mõõtmise korral on saavutatud vähenemine 2850 W ning puudujääk 150 W. Puuduvad mõõtmised märgi teadmata tulemuseks. Tühistamisel kontrolli taastumist ja järgnenud tarbimise kasvu.
- Päris mFRR-i eel tuleb BSP-ga kinnitada eelkvalifitseerimine, lähtejoon, mõõtmised, ajastus, aruandlus, katkestused ja vastutus. Simulatsiooni numbrid ei ole turutingimused. Hoia pärisadapter vaikimisi väljas.

## 6. Arendusetapid ja vastuvõtt

| Töö | Eeldus | Lõpetamiskriteerium | h |
|---|---|---|---:|
| S0 Compose ja CI | puudub | Puhas keskkond käivitub, migratsioon kordub ja postgres säilib | 6–10 |
| S1 identiteet ja ACL | S0 | Kaks testkarpi. Vale CA, võõras topic ja tühistatud sertifikaat tõrjutud | 10–18 |
| S2 skeemid ja simulaator | S1 | Kõik näited läbivad skeemitesti. Vigane versioon, liiga pikk sõnum ja vale ID tõrjutud | 8–16 |
| S3 seire | S2, hiljem F3 | Grafanas ac_w, grid_w, q, andmevanus, RTT ja katkestused. Duplikaat ei lisa rida | 8–16 |
| S4 juhtimine | S3 | 60 s näide, kordus, restart, aegumine, hiline ACK ja vabastus kontrollitud | 16–28 |
| S5 päevaplaan | S4 | Kellakeeramine, kattuvad intervallid, aegunud plaan ja internetita töö testitud | 8–16 |
| S6 MockProvider | S4, F7 | 3200 → 200 W test ja osalise täitmise raport, alarm andmelünga korral | 12–24 |
| S7 käitamine | S5, S6 | Varukoopiast taastamine, sertifikaadivahetus ning vigase OTA tagasipööre pilootseadmel | 12–24 |

### Esimene ühine demonstratsioon

- [ ] Käivita ainult box_sim_01. Ava seirevaade ja jälgi vähemalt kolme järjestikust värsket mõõtmist.
- [ ] Saada eespool kirjeldatud käsk kaks korda sama võtmega. Oota üht andmebaasikirjet, üht seadme rakendust ja kahte identset HTTP vastuse ID-d.
- [ ] Katkesta server pärast applied sündmust. Simulaator vabastab piirangu iseseisvalt. Taastumisel kontrolli tegelikku olekut. Puuduvat ACK-i ei asendata oletusega.
- [ ] Korda päris ESP-ga esmalt lugemisrežiimis. Füüsiline kirjutus sõltub F4 vabastuskatsest. Salvesta versioonid, ajatemplid, graafik ja tulemus docs/evidence alla.
- [ ] Piloodi ajal jälgi ka worker’i viimast sündmust, saatmata käskude vanust, sertifikaatide aegumist, ketta täituvust, varukoopia vanust ja vabastuse vigu. Vabastuse vea puhul peata saidi uued käsud ja nõua kohapealset kinnitust.

## Viited

- [Eclipse Mosquitto konfiguratsioon](https://mosquitto.org/man/mosquitto-conf-5.html)
- [OASIS MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html)
- [Eleringi reguleerimisteenus](https://www.elering.ee/reguleerimisteenus) ja [agregeerimisteenus](https://elering.ee/agregeerimisteenus)
