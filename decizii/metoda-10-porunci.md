# Cele 10 porunci ale metodei AiVenture

Versiune 1.0 · 2026-12-21 · decizia D14 din `decizii.json`

Se aplică oricărei verificări AiVenture (GEO-00…GEO-11, AI-LENS, 3WEBOBS, AUDIT-AI, barometre, studii de caz), pentru orice firmă și orice pagină. AiVenture S.R.L. trece prima prin propriul audit, înaintea oricărui client.

## 1. Nu știm ≠ lipsește
Fiecare semnal are una din cele cinci stări:

| Stare | Sens | Intră în scor |
| --- | --- | --- |
| 🟢 Găsit | dovadă verificată | da (2) |
| 🟡 Parțial | dovadă incompletă sau insuficient corelată | da (1) |
| 🔴 Negăsit | căutarea s-a făcut, informația lipsește din perimetru | da (0) |
| ⚪ NV | neverificat: căutarea nu s-a făcut sau nu s-a putut finaliza | nu, dar se afișează |
| ⚫ NA | neaplicabil serviciului sau firmei | nu, dar se afișează |

## 2. Niciun scor fără acoperire
Scorul se afișează mereu împreună cu acoperirea, la aceeași mărime: „100/100 · 19/28 verificate (68%)”. Sub 80% acoperire, rezultatul se numește „evaluare parțială”.

## 3. Afirmația ≤ dovada
Fiecare 🟢 are sursă, dată și dovadă. Un criteriu fără regulă de calcul rămâne ⚪ NV — nu primește punctaj, nici prin estimare.

## 4. Perimetrul se declară la fiecare semnal
- ON-PAGE — pagina introdusă;
- ON-SITE — restul domeniului (studii, dovezi, cazuri, resurse);
- OFF-SITE — ce confirmă alții (registre, presă, recenzii, profiluri);
- LUMEA AI — ce răspund, citează și recomandă efectiv motoarele.

URL-ul este punctul de intrare. Firma este obiectul auditului. Întregul ei ecosistem informațional este perimetrul de verificare.

## 5. Fiecare treaptă se dovedește separat
Permisiune → acces efectiv → citire → indexare → menționare → citare → recomandare → contact → venit.

Dovada unei trepte nu o dovedește pe următoarea (exemplu: robots.txt dovedește permisiunea, nu și trecerea prin firewall).

## 6. Datele de actualizare sunt reale
O dată (`dateModified`, `lastmod`, „Actualizat”) se schimbă doar când se schimbă conținutul paginii, nu la fiecare publicare.

## 7. O singură sursă de adevăr, două forme
Textul vizibil și JSON-LD-ul spun același lucru: aceeași adresă, același preț, aceleași condiții. Nimic ascuns doar pentru roboți.

## 8. Clientul vede rezultatul, nu bucătăria
Fără nume de unelte, furnizori sau fișiere interne — nici în textul vizibil, nici în JSON-LD.

## 9. ÎNAINTE și DUPĂ se măsoară identic
Aceleași întrebări, aceleași motoare, același perimetru, cu dată, amprentă SHA-256 și OpenTimestamps. O diferență observată nu dovedește singură cauza.

## 10. „Gata” înseamnă verificat live
Treptele sunt Generated → Deployed → Live → Verified. Raportul spune treapta exactă atinsă și ce a rămas nefăcut.

---

## De unde vin (21 decembrie 2026)
Fiecare poruncă corectează o greșeală reală găsită la auditul paginii GEO-00:

| Greșeala | Porunca încălcată |
| --- | --- |
| Raport „14/14 🟢”, deși legăturile înapoi și corecția ofertei lipseau | 3, 10 |
| GEO-00 își dădea 100/100 cu 19 din 28 de criterii verificate | 2 |
| 9 criterii afișate fără regulă de calcul | 1, 3 |
| Criteriul „Robots.txt și WAF” verifica doar robots.txt | 5 |
| Oferta din tarif trimitea la o adresă redirecționată, cu altă descriere | 7 |
| Note interne în descrierea publică a catalogului; „Cloudflare” în antet | 8 |
| Data paginii schimbată la o publicare care nu a atins pagina | 6 |
| Motorul citea doar pagina introdusă, nu studiile de pe site | 4 |
