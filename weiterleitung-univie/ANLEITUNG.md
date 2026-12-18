# Weiterleitung von bahr.univie.ac.at auf bahr.acdh.oeaw.ac.at

Die Website zu Hermann Bahr ist auf <https://bahr.acdh.oeaw.ac.at> umgezogen. Die alte Adresse
soll künftig jede alte URL auf die passende neue Seite weiterleiten, damit zitierte Links
weiter funktionieren.

Dazu wird im Webverzeichnis von bahr.univie.ac.at die `.htaccess` von Drupal durch eine fertige
Datei ersetzt. Drupal selbst bleibt vorerst unverändert liegen, wird aber nicht mehr aufgerufen.

| Datei | Verwendung |
|---|---|
| [htaccess-302.txt](htaccess-302.txt) | Probebetrieb (vorläufige Weiterleitung) |
| [htaccess-301.txt](htaccess-301.txt) | endgültig (dauerhafte Weiterleitung) |

Beide Dateien enthalten dieselben Regeln und unterscheiden sich nur im Statuscode. Mit 302 wird
begonnen, weil Browser eine 301 dauerhaft speichern und ein Fehler dann schwer zurückzuholen ist.

## Voraussetzungen

- Schreibzugriff auf das Webverzeichnis, in dem `index.php` und `.htaccess` von Drupal liegen
  (im Folgenden `WEBROOT`)
- Apache mit `mod_rewrite`, und `.htaccess`-Dateien müssen dort ausgewertet werden (`AllowOverride`)

## 1. Sichern

1. Die Drupal-Datenbank exportieren.
2. Das gesamte Webverzeichnis kopieren, einschließlich `sites/all` und `sites/default/files`.
   Die Sicherung außerhalb des Webverzeichnisses ablegen, sie enthält Zugangsdaten.
3. Die bisherige `.htaccess` zusätzlich griffbereit aufheben:

   ```bash
   cd WEBROOT
   cp -p .htaccess ~/htaccess-drupal-original
   ```

## 2. Probebetrieb mit 302

`htaccess-302.txt` ins Webverzeichnis hochladen und als `.htaccess` einsetzen:

```bash
cd WEBROOT
mv htaccess-302.txt .htaccess
chmod 644 .htaccess
```

Die Datei **ersetzt** die alte `.htaccess` vollständig. Bitte nicht an die Drupal-Regeln anhängen,
sonst greifen diese zuerst. Ein Neustart von Apache ist nicht nötig.

Ab jetzt ist auch die Drupal-Verwaltung nicht mehr erreichbar. Das ist beabsichtigt.

## 3. Prüfen

```bash
for p in / /leben /bibliografie/49643 /node/90884 /ereignis/27845 \
         /sites/all/ks/17-summula.pdf /sites/all/txt/aktion/1911_kerr.pdf; do
  curl -s -o /dev/null -w "%{http_code}  $p  ->  %{redirect_url}\n" "https://bahr.univie.ac.at$p"
done
```

Erwartet wird jeweils der Status 302 und dieses Ziel:

| Alter Pfad | Ziel |
|---|---|
| `/` | `https://bahr.acdh.oeaw.ac.at/` |
| `/leben` | `https://bahr.acdh.oeaw.ac.at/leben.html` |
| `/bibliografie/49643` | `https://bahr.acdh.oeaw.ac.at/bibliografie__posthume-veroeffentlichungen.html` |
| `/node/90884` | `https://bahr.acdh.oeaw.ac.at/bibliografie.html` |
| `/ereignis/27845` | `https://bahr.acdh.oeaw.ac.at/leben.html#node27845` |
| `/sites/all/ks/17-summula.pdf` | `https://bahr.acdh.oeaw.ac.at/ks/17-summula.pdf` |
| `/sites/all/txt/aktion/1911_kerr.pdf` | `https://archive.org/download/hermann-bahr-texte/aktion/1911_kerr.pdf` |

Bitte auch `https://www.univie.ac.at/bahr/node/90884` im Browser öffnen. Diese ältere Adresse leitet
bereits auf bahr.univie.ac.at weiter und muss am Ende ebenfalls auf der neuen Seite landen.

### Wenn etwas nicht stimmt

| Beobachtung | Wahrscheinliche Ursache |
|---|---|
| Die alte Website erscheint unverändert | Die `.htaccess` wird nicht ausgewertet (`AllowOverride None`), oder die Rewrite-Regeln stehen in der Apache-Konfiguration. Dann müssen die Regeln dort eingetragen werden, siehe unten. |
| Fehler 500 auf allen Seiten | `mod_rewrite` fehlt, oder eine Direktive ist nicht erlaubt. Das Apache-Fehlerprotokoll nennt die Zeile. |
| Seiten werden weitergeleitet, Dateien unter `/sites/…` aber nicht | In einem Unterordner liegt eine eigene `.htaccess` mit `RewriteEngine`. Diese umbenennen. |

Regeln in der Apache-Konfiguration: den Inhalt der Datei unverändert in einen
`<Directory "WEBROOT">`-Block des VirtualHost setzen (nicht direkt in den VirtualHost, dort
beginnen die Pfade mit einem Schrägstrich und die Regeln greifen nicht) und Apache neu laden.

**Zurück zum alten Zustand:**

```bash
cp -p ~/htaccess-drupal-original WEBROOT/.htaccess
```

## 4. Endgültig umstellen auf 301

Wenn im Probebetrieb etwa eine Woche lang keine Probleme aufgetreten sind, `htaccess-301.txt` auf
dieselbe Weise als `.htaccess` einsetzen und die Prüfung aus Schritt 3 wiederholen. Nun muss überall
301 stehen. Erst damit übernehmen Suchmaschinen die neuen Adressen.

## 5. Danach

- **Dauerhaft bestehen bleiben müssen** die Subdomain bahr.univie.ac.at, ihr HTTPS-Zertifikat, der
  Webserver mit dieser `.htaccess` und die Weiterleitung von `www.univie.ac.at/bahr`.
- Drupal, PHP und die Datenbank werden für die Weiterleitung nicht gebraucht. Sie können nach
  Rücksprache mit Martin Anton Müller entfernt werden, sobald die Sicherung geprüft ist.
- Drupal bitte nicht mehr aktualisieren: Ein Update kann die `.htaccess` überschreiben.
