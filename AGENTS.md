# pesa-server · Codexi ja Claude Code’i juhised

## Ühised reeglid kolme repo jaoks

1. **Määra töö ulatus.** Loe sihtrepo `AGENTS.md`, `README.md`, `STATUS.md` ja ülesandega seotud tehniline plaan. Kontrolli `git rev-parse --show-toplevel` ning `git status --short --branch`. Kui Codexi peamine kaust ja ülesande siht erinevad, kasuta sihtrepo täpset teed. Ära eelda, et teise kausta juhised laaditi automaatselt.
2. **Leia seotud repod.** Tavapaigutus on `../pesa-hub` (ESP32-C6), `../pesa-server` (keskserver) ja `../pesa-specs` (ühine protokoll). Kui töökoopiad asuvad mujal, kasuta projektile lisatud kaustu. Suhtle kasutajaga eesti keeles ning kasuta koodis ingliskeelseid nimesid.
3. **Hoia muudatused sihtrepos.** Vaikimisi loe naaberreposid ainult analüüsiks. Muuda neid üksnes kasutaja selgel tellimusel. Enne muutmist loe ka selle repo juhised. Hoia harud, muudatused ja testitulemused repo kaupa lahus. Säilita teiste pooleliolev töö. Ära tee push’i, ühenda harusid ega juuruta teenuseid ilma tellimuseta.
4. **Kontrolli versiooni enne sidekoodi muutmist.** Loe `contract/VERSION`, käivita sihtrepo juures `python3 tools/contract.py` ja kontrolli `contract.lock`. Võrdle `../pesa-specs/VERSION` ja `../pesa-specs/SHA256SUMS` kohaliku koopiaga. Loe ülesandega seotud protokollikirjeldus, skeem ning näide. Võrdluseks piisab lugemisest. Ära vaheta naaberrepo haru ega uuenda seda automaatselt.
5. **Erista ühist spetsifikatsiooni ja rakenduse versiooni.** `pesa-specs` määrab MQTT teemad, HTTPS API, käsu elutsükli, sõnumiväljad, ühikud, tüübid ning versioonireeglid. Rakenda sihtrepos kinnitatud `contract/` versiooni. Uuem haru või versioon ei anna luba protokolli muuta. Kui versioonid erinevad, otsi vastavat kinnitatud tagi või commit’i ja kirjelda erinevust. Kui versioon on sama, kuid manifest erineb, peata vastuolust sõltuv osa ja selgita, milline väljalase vajab kinnitamist.
6. **Käsitle puuduvat infot ausalt.** Kui `pesa-specs` pole saadaval, jätka kontrollitud kohaliku koopia piires ja märgi võrdlus tegemata. Kui koopia kontroll ebaõnnestub, ära kirjuta kontrollsummat vea varjamiseks üle. Puuduva nõude korral paku muudatus välja, jätka sõltumatut tööd ja ära leiuta välju, teemasid, ühikuid ega registriaadresse.
7. **Uuenda lepingut ainult tellitud versioonivahetusel.** Alusta muudatusest `pesa-specs` repos. Pärast ülevaatust impordi terviklik väljalase koos failidega `VERSION`, `SHA256SUMS` ja kataloogidega `protocols/`, `schemas/`, `examples/`. Uuenda `contract.lock` ning testi eraldi mõlemas tarbijas. Ära paranda üksikut skeemi käsitsi `contract/` sees.
8. **Tõenda ühilduvust.** Sidemuutusel testi vähemalt üht kehtivat näidet ja üht asjakohast vigast sisendit. Kui parser või test puudub, lisa ülesande ulatuses vajalik test või märgi puudujääk. Räsi kontrollib koopia sidusust, mitte rakenduse käitumist. Ära kasuta pärisandmeid, ligipääsuvõtmeid ega tootmisseadmeid vaikimisi. Kasuta simulaatorit.
9. **Lõpeta kontrolliga.** Pärast arendust käivita asjakohased README testid, `git diff --check` ja `git status --short`. Vaata üle ka uued failid. Uuenda sihtrepo `STATUS.md` tööjärge, kui ülesanne lubab kirjutamist. Erista kohalik test, simulatsioon, CI, kompileerimine ja riistvarakatse. Nimeta tegelikud tulemused, tegemata kontrollid ning järgmine samm. Ainult ülevaatuse korral jäta kõik failid muutmata.

## Keskserveri tööpiirid

- Loe `docs/server.md`. Kasuta Python 3.12, FastAPI ja Docker Compose’i. Hoia API, MQTT töötlus, andmebaas ning teenusepakkujate adapterid lahus.
- Esialgne S0a töö on API käivitamine, kohalik PostgreSQL, Alembicu esimene migratsioon ja püsivustest. Kontrolli `STATUS.md` järgi tööjärge. Hoia `/health/ready` vastus 503, kuni nõutavad sõltuvused on kontrollitud.
- Ära ava avalikke porte, nõrgenda autentimist, kustuta püsimahtusid ega saada päris juhtimiskäske ilma vastava tellimuseta. Kasuta testidentiteete ja isoleeritud andmeid. Server ei saada tooreid registrikirjutusi. MQTT edastuskinnitus ei tõenda füüsilist rakendumist.
- Käivita allolevad kontrollid repo juures. API sõltuvustega keskkonnas lisa `PYTHONPATH=. python3 tests/api_check.py`. Compose’i konfiguratsiooni kontroll ei tõenda teenuste käivitumist.

```sh
python3 tools/contract.py
python3 -m unittest discover -s tests -v
python3 -m app.monitor
docker compose config --quiet
```
