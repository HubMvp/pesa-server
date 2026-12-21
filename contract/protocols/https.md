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
