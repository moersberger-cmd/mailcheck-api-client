# mailcheck-api-client

Zero-Dependency-Clients (Python, JavaScript/ESM und PHP) für die öffentliche JSON-API von [MailCheck](https://mailcheck.moersbergerit.de/) zur Erkennung von Wegwerf-E-Mail-Adressen und Alias-Diensten.

Die API prüft E-Mail-Adressen und Domains gegen über 95.000 nächtlich aktualisierte Wegwerf-Domains (u. a. `disposable-email-domains`, `burner-email-providers`, `fakefilter`, `mailchecker`, `groundcat`), Syntax, MX-Einträge und Domain-Signale. Geprüfte Adressen werden nicht gespeichert; es findet keine SMTP-Probe statt.

- API-Dokumentation: [mailcheck.moersbergerit.de/api.html](https://mailcheck.moersbergerit.de/api.html)
- OpenAPI-Schema: `https://mailcheck.moersbergerit.de/api/v1/openapi.json`
- Kostenlos ohne Schlüssel: bis 10 Anfragen/Minute und 500 Anfragen/Tag je IP-Adresse (mit optionalem `X-API-Key` höhere Limits).

## Python (Standardbibliothek, ab 3.10)

```python
from mailcheck import MailCheckClient

client = MailCheckClient()  # optional: MailCheckClient(api_key="mc_...")
res = client.check_email("test@mailinator.com")
print(res["ergebnis"], res["empfehlung"], res["punkte"])
# wegwerf ablehnen 98

if client.should_block("test@mailinator.com"):
    print("Wegwerf-Adresse blockieren")
```

## JavaScript / Node.js (ESM, ab Node 18 / Browser)

```js
import { MailCheckClient } from "./mailcheck.mjs";

const client = new MailCheckClient(); // optional: { apiKey: "mc_..." }
const res = await client.checkEmail("test@mailinator.com");
console.log(res.ergebnis, res.empfehlung, res.punkte);
```

## PHP (cURL)

Siehe [`examples/mailcheck.php`](examples/mailcheck.php).

## Endpunkte

| Methode & Pfad | Funktion |
|---|---|
| `POST /api/v1/pruefen` | Einzelne E-Mail-Adresse prüfen (`{"email": "..."}`) |
| `POST /api/v1/pruefen/stapel` | Stapelprüfung mehrerer E-Mail-Adressen (`{"emails": [...]}`) |
| `POST /api/v1/domains/pruefen` | Mehrere Domains direkt prüfen (`{"domains": [...]}`) |
| `GET /api/v1/stand` | Aktueller Stand der Sperrlisten und Quellen |

## Tests ausführen

```bash
python3 -m unittest discover -s tests
node --test tests/test_client.mjs
```

## Lizenz

MIT – siehe [`LICENSE`](LICENSE).
