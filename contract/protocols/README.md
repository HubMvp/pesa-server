# MQTT v1 · 1.0.0-rc.1

[mqtt.md](mqtt.md) kirjeldab plaanitud käitumist. Skeemid katavad kaheksa teema sõnumikuju. Iga näide on eraldi fiktiivne katse. Staatilised ajatemplid on mõeldud testkellale. Simulaator peab asendama kõik identiteedid testidentiteetidega.

Skeem ei kontrolli sertifikaati, järjekorda, kehtivusakent, tegelikke võimsuspiire ega taasesitust. Need kontrollid jäävad mõlemasse rakendusse. Ajasünkroonita võib saata status ja telemetry. Juhtimine on suletud. HTTPS-i plaan on eraldi dokumendis.

Enne stabiilset versiooni kinnitada mõlema tarbijaga mõõtepunktide tüübid, limiitide võtmed, vabastuse semantika ning vigaste kellade käsitlus. Lisa iga muutuse juurde positiivne ja negatiivne test.
