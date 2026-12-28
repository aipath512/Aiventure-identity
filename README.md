# aiventure-identity

Masterul unic al identității AiVenture S.R.L. Tot ce privește firma (date legale, contact, profiluri, rețea, texte, logo, favicon-uri, ofertă, decizii) se editează **doar aici**. Site-urile, Workerul de rețea și schema.org/meta se generează din acest depozit.

## Structură
- `identitate/aiventure-identity.json` — masterul. `null` = lipsă (nimic nu se inventează); lista `lipsuri` arată ce rămâne de completat.
- `identitate/aiventure-relatii.json` — relațiile dintre entități: nume, inversă, cardinalitate în ambele sensuri, perimetru intern/extern, sursa valorii.
- `identitate/aiventure-istoric.json` — istoricul valorilor: perioadă de valabilitate, evoluție sau corecție.
- `control/verifica_relatii.py` — citește paginile live și semnalează contradicțiile; nu modifică nimic.
- `control/tabel_ai.py` — generează tabelul relațiilor din aiventure.ro/ai/; tabelul nu se editează în pagină.
- `control/fotografie.py` — fotografia amprentei și delta între două sesiuni H. Fotografiile înghețate: aipath512/firmsfinder, `sesiuni/`; registrul: `sesiuni/registru-sesiuni.json`.
- `brand/` — logo (512, 256 în WebP/JPG/PNG), favicon-uri, manifest, `head-snippet.html`; `brand/variante/` = variante neoficiale.
- `decizii/decizii.json` — registrul deciziilor.

## Reguli
1. E-mail oficial pe site-urile rețelei: contact@aiventure.ro; pe 5thelement.ai: contact@5thelement.ai (D13, 2026-12-07).
2. Fișierele se modifică prin pull request, din browser; nu se ține nicio copie locală.
3. Numele de bază al fișierelor nu se schimbă; versiunea stă în câmpul `_meta` și în istoricul Git.
4. Tot conținutul este public.

## Stare
v1.0 (2026-10-20). Urmează: acțiune GitHub care publică masterul în KV și pe un URL public, Workerul de rețea care îl citește, validator de completitudine.
