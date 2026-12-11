# CIaaS V3 · MVP 490 · Optimizare 1 · 11 decembrie 2026

[Notebook Colab și arhiva CIaaS-Opt1.zip](https://colab.research.google.com/github/DanielRoscaCIaaS/ciaas-superintelligence-t4/blob/v3.0.1-mvp-opt1/releases/v3-mvp-opt1/CIaaS.ipynb)

## Cum se citesc măsurătorile

O singură placă T4, trei noduri logice în B. 490 de fișe, 454 de antrenare și aceleași 36 de evaluare repetată. Model de ordonare a perechilor de operații cu trăsături de text și opt sloturi. Măsurăm trecerea unui prag pe acest set. Nu este un test independent de generalizare. Cele nouă fișe V3 rezervate rămân izolate.

Fiecare interval NVML contribuie cu (mW inițiali + mW finali) × secunde / 7.200.000 Wh. Au fost verificate monotonia, integrarea și prima trecere în cele 18 rulări originale, cu 40 de evaluări per rulare. În arhiva inițială există valoarea cumulată la evaluare, dar nu fiecare citire suplimentară de putere de la capătul intervalului. Energia totală se reproduce din traseul periodic. A2 a trecut la 25 de pași în toate cele trei cazuri, cu un singur eșantion periodic disponibil înaintea pragului. A1 a trecut la 50, 25 și 75 de pași.

Scenariul GPU folosește un factor comun de 179,173975666 gCO₂e/kWh. Sursa este audit92-emissions.csv din 9 decembrie, CodeCarbon 3.3.3, machine, USA, District of Columbia, PUE 1, în care 0,0001447229167960093 kg împărțit la 0,000807722864093456 kWh și înmulțit cu 1.000 dă intensitatea efectivă. Este o referință de sensibilitate din alt test. Nu cunoaștem locația fizică Colab. Țările rețetelor nu stabilesc rețeaua electrică. Formula este gCO₂e = Wh GPU × intensitate / 1.000. Pentru alt factor I se înmulțesc toate gramele cu I/179,173975666. Procentele coincid prin construcție. CPU, RAM, infrastructura, rețeaua fizică, pregătirea datelor și emisiile de fabricație nu sunt incluse. Total sistem necunoscut pentru toate rulările curente.

## Referința istorică

În arhiva CIaaS-Superintelligence-T4-five-seed-release.zip, paired_slow_food_benchmark.py a pornit EmissionsTracker înainte de antrenare, cu interval de măsurare de o secundă. Fereastra cuprinde train și validation. Testul a urmat după stop. Codul a înmulțit kg CO₂e returnate de stop cu 1.000 și a numit greșit rezultatul energy_wh_total. Media a cinci procente pereche din all_seed_results.csv este 24,4575832% (IC 95% Student 5,27–43,65%). Mediile sunt 0,0122248 și 0,0090106 gCO₂e. Versiunea, intensitatea, geografia și consumul pe componente nu se recuperează din arhiva veche. Acesta era un indicator CodeCarbon pentru componentele urmărite, nu un contor de priză. Nu se poate converti retrospectiv în Wh. Metoda de agregare este reproductibilă. Metoda fizică completă nu este transferabilă la NVML singur.

## MVP original · trei seed-uri · medii per rulare

|Braț|Wh la 1.000|gCO₂e la 1.000|Wh la prag aprox.|gCO₂e la prag aprox.|
|---|---:|---:|---:|---:|
|A1|0,0181641|0,00325453|0,0008724|0,00015631|
|A2|0,0172305|0,00308726|0,0003948|0,00007074|
|A3|0,0170396|0,00305305|0,0009981|0,00017884|
|A4|0,0164797|0,00295274|0,0008058|0,00014437|
|B1|0,0502292|0,00899977|0,0012905|0,00023122|
|B5|0,0767209|0,01374638|0,0029958|0,00053678|

Raportul mediilor la 1.000 de pași dă A2 față de A1 +5,14% economie, 0,00093359 Wh și 0,00016728 g. B5 față de B1 −52,74%, surplus 0,02649164 Wh și 0,00474661 g. La prag, estimările inițiale sunt +54,75% și respectiv −132,15%. Folosind media procentelor ca în Slow Food 22, A2 are +5,10% la 1.000 pași și aproximativ +39,57% la prag. Rezultatele vechi și noi nu sunt direct comparabile.

## Optimizare A · 128 seed-uri comune · 8 blocuri pereche a câte 16

Evaluare la 25 de pași, maximum 1.000, prima acuratețe ≥65% simultan cu loss ≤0,68. Toate cele 512 încercări au trecut. Blocurile includ inițializarea fiecărui model, antrenarea și evaluarea, fără construirea trăsăturilor, încălzire sau arhivare. Ordine echilibrată. Buget identic de reprezentare, 274.492 unități per corpus. Consumul efectiv variază cu oprirea. În fiecare bloc NVML a înregistrat 10–24 citiri, incluzând capătul ferestrei. Unitatea statistică energetică este blocul, nu fiecare seed.

|Braț|Pași medii|Acuratețe|Loss|Wh/încercare|gCO₂e/încercare|
|---|---:|---:|---:|---:|---:|
|A1|54,10|67,17%|0,6234|0,000940992|0,000168601|
|A2|29,30|67,05%|0,6525|0,000495794|0,000088833|
|A3|52,93|66,98%|0,6257|0,000863566|0,000154729|
|A4|54,30|67,19%|0,6228|0,000904487|0,000162061|

A2 economisește 47,31% față de A1, 42,59% față de A3 și 45,19% față de A4 prin raportul mediilor. Media procentelor pereche A1–A2 este 46,51%, IC 95% Student pe 8 blocuri 40,41–52,61%. Intervalul descrie variația între blocuri pe un singur GPU. Nu probează egalitatea exactă a loss-ului, menținerea pragului, eficiența integrală sau replicarea externă.

## Optimizare B · trei seed-uri · profilare separată

|Braț|Wh la 1.000|gCO₂e la 1.000|Acuratețe|Loss|Wh la primul prag|
|---|---:|---:|---:|---:|---:|
|B1p|0,05550021|0,00994419|73,41%|0,5823|0,00155352|
|B5p|0,07850199|0,01406551|63,21%|1,7113|0,00363613|
|B6|0,05428649|0,00972673|69,01%|0,6729|0,00276265|

|Alocare medie Wh prin interpolarea puterii|B5p|B6|
|---|---:|---:|
|Învățare locală|0,02526709|0,02553274|
|Codificare|0,01135757|0,00025931|
|Transfer local și decodificare|0,00754455|0,00025355|
|Acces cache|—|0,00107807|
|Integrare|0,01925286|0,01220805|
|Prima actualizare locală după integrare|0,01265700|0,01252782|
|Evaluare|0,00239439|0,00239227|
|Pornire și încheiere|0,00002853|0,00003470|

Sincronizările GPU au cost propriu. Fazele sunt prea scurte pentru măsurători electrice independente. B5p serializează JSON și reconstruiește tensori la fiecare transfer, omite textul și înlocuiește un sfert din actualizările locale cu perechi doar P. B6 folosește un exemplu per semnătură P per expeditor, include context textual comprimat și reutilizează o memorie comună. Din 144.000 perechi primite, 109.323 la B5p și 124.402 la B6 au fost repetări pentru receptor. Repetarea unei perechi nu dovedește inutilitatea calculului. Consumul redundant separat nu este identificabil din loturi mixte și nu se adună încă o dată. Efectul contextului și al memoriei nu poate fi separat aici.

B6 față de B5p economisește 30,85%, 0,02421549 Wh și 0,00433879 g. Față de B1p economisește 2,19%, 0,00121372 Wh și 0,00021747 g la pași ficși, dar pierde 4,40 puncte procentuale. La primul prag B6 consumă aproximativ 77,83% în plus față de B1p. Ținta distribuită rămâne neatinsă.

## Dovezi

[Public evidence and reproduction guide](README.md) · Public edition uses numerical features. The original source-text package remains private.

## Project context and contact

An AI research project within Place Branding Hunedoara and the Just Transition of the Jiu Valley — The Land of the Momârlani. Strategic growth context: UNRIVALS — Fractional CMO + Growth ABM for Big Tech.

- **English methodology:** [Europe Genesys — Superintelligence](https://europegenesys.com/superintelligence)
- **Romanian context:** [Ținutul Momârlanilor — Bucătăria chineză](https://tinutulmomarlanilor.ro/bucataria-chineza/)
- **Place-branding and strategic growth context:** [UNRIVALS — Place Branding Hunedoara](https://unrivals.com/place-branding-hunedoara) · **Fractional CMO + Growth ABM for Big Tech**

**Media contact / Investor Relations**

[daniel.rosca@unrivals.ro](mailto:daniel.rosca@unrivals.ro) · [letstalk@b2b-strategy.ro](mailto:letstalk@b2b-strategy.ro) · [roscadaniel@gmail.com](mailto:roscadaniel@gmail.com) · +40 758 273 142
