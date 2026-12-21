## Ühine andmesideleping v1

Muudatus algab pesa-specs repositooriumi ülevaatusest. Hoida masinloetavat lepingut kataloogis `schemas/v1/` (JSON Schema 2020-12). Lõppeesmärk on kontrollida samu näiteid C++ ja serveri parseriga. Ühildumatu muudatus saab uue teemaversiooni.

Karp algatab MQTT 5 ühenduse (TCP 8883, mTLS, puhas seanss, seansi aegumine 0, keepalive 30 s). HTTPS 443 kasutab sama seadmeidentiteeti. Teema algus on `ems/v1/{device_id}/`. ID tähestik on `[a-z0-9_-]{1,48}`. Üks karp kuulub ühele majapidamisele. `asset_id` tähistab selle all olevat ressurssi. Kasutada UTF-8 JSON-i kuni 4096 baiti sõnumi kohta. Ületäitumisel keelduda enne JSON-i parsimist. Kõigis sõnumites on `v=1` ja `device_id`, mis peab vastama teemale.

| Lõpp | Avaldaja → lugeja | QoS / retain | Sisu ja sagedus |
|---|---|---|---|
| status | karp → server | 1 / jah | boot_id, online, fw, mode, time_ok. Ühendusel ja iga 30 s. LWT saadab sama boot_id ja online=false |
| capabilities | karp → server | 1 / jah | assets koos mudeli, profiili, toetatud käskude ja piiridega. Käivitusel ning muutusel |
| telemetry | karp → server | 0 / ei | Näide allpool, iga 5 s ja katses iga 1 s |
| availability | karp → server | 1 / ei | boot_id, ts, up_w, down_w, duration_s, valid_until, reason. Iga 10 s, kehtib 20 s |
| command | server → karp | 1 / ei | Üks ajaliselt piiratud käsk. MQTT Message Expiry kuni käsu lõpuni |
| ack | karp → server | 1 / ei | Käsu olekumuutus koos põhjusega |
| event | karp → server | 1 / ei | event_id, boot_id, ts, severity, code, asset_id |
| sync | server → karp | 1 / ei | Soovitus kontrollida HTTPS-i kaudu config_rev ja plan_rev väärtusi |

### Mõõtmise näide

```json
{"v":1,"device_id":"box_001","boot_id":"b70ed32441014a539abf53bfcd330a01","seq":42,"ts":"2026-12-21T10:00:00Z","points":[{"asset_id":"hyd_01","key":"ac_w","value":4200,"q":"good","age_ms":230},{"asset_id":"pcc","key":"grid_w","value":-1200,"q":"good","age_ms":310}]}
```

Kõik ajatemplid on UTC RFC 3339. Kellata mõõtmisel on ts=null ja server märgib vastuvõtuaja eraldi. boot_id on igal käivitusel uus juhuslik 128-bitine hex-string, seq kasvab ühe käivituse piires. Võimsus on täisarv vattides. grid_w > 0 on import, batt_w > 0 tühjendamine, ac_w > 0 inverteri AC-väljund. q on good, stale, bad või unsupported. Puuduv väärtus on null. Vanus mõõdetakse kontrolleri monotoonse kellaga. Toorest päringuviga ei teisendata nullvatiks.

### Ajutise käsu ja vastuse näited

```json
{"v":1,"device_id":"box_001","boot_id":"b70ed32441014a539abf53bfcd330a01","command_id":"lab-0001","seq":17,"asset_id":"hyd_01","kind":"set_ac_limit_w","value":3000,"issued_at":"2026-12-21T10:00:00Z","valid_from":"2026-12-21T10:00:00Z","valid_until":"2026-12-21T10:01:00Z","source":"lab"}
```

```json
{"v":1,"device_id":"box_001","boot_id":"b70ed32441014a539abf53bfcd330a01","command_id":"lab-0001","step":2,"state":"applied","reason":"readback_ok","ts":"2026-12-21T10:00:02Z","actual_w":2750}
```

Näide on simulaatori jaoks. `set_ac_limit_w` piirab inverteri AC-väljundit üksnes vastava kinnitatud võimekuse korral. `set_battery_w` määrab aku võimsuse. `set_grid_w` määrab liitumispunkti absoluutse eesmärgi. `release` nõuab välja `target_command_id` ning jätab value välja. Käsk ei sisalda siiniaadresse. Võrgust tulnud vaba registrikirjutus on keelatud.

1. Kontrolli skeemi, ID-sid ja aktiivset boot_id-d. Sama command_id ning sama sisu korral tagasta viimane ACK ilma uut kirjutust tegemata. Muutunud sisu korral vastus rejected/id_conflict. Säilita viimased 32 tulemust RAM-is. Vanemad kordused tõkestab kasvav käsu seq seadme ja käivituse kohta, eraldi telemeetria loendurist.
2. Nõua sünkroonitud aega, issued_at ≤ valid_from ≤ nüüd < valid_until ning kestust issued_at-st kuni 300 s. Tulevased ajakavad liiguvad plaani kaudu. Teisenda allesjäänud aeg monotoonseks tähtajaks, mida kellamuutus ei pikenda. Kõik erandid peale kohaliku vabastuse sulgevad uue juhtimise.
3. Kontrolli kohalikku luba, andmete värskust, võimekust, piire ja konflikte. Üks aktiivne kaugkäsk karbi kohta. Uus konkureeriv käsk saab rejected/busy. Vabastada saab ainult sobiva aktiivse käsu. Keeldu põhjusega nt clock_invalid, expired, wrong_boot, unsupported, stale_meter või out_of_range.
4. ACK olekud on accepted → applied → released või rejected, failed, expired. step kasvab iga sündmusega. applied nõuab seadme seadeväärtuse tagasilugemist või tõendatud režiimi muutust. Tegelik mõõdetud mõju raporteeritakse eraldi. Kui puudub tõend, ei tohi tagastada applied. Vabastuskäsu tulemus seotakse ka algse käsuga.
5. Tähtajal vabasta ajutine juhtimine, kontrolli tulemust ja tagasta expired koos põhjusega released_ok. Vabastuse vea korral failed/release_failed, alarm ja edasise juhtimise blokeering. Ühenduse taastumine ei taaskäivita käsku.
