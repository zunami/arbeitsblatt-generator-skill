# Mehrtaegige Schularbeitsvorbereitung und intelligente Mischung (0.1.7)

## Ablauf

1. Lehrerstoff und tatsaechliche Buchvorlage getrennt erfassen: Quellen-ID, Ausgabe, Seite, Aufgabennummer/Teilauftrag, Lernziel, Aufgabenfamilie, konkrete Darstellungs- und Ausfuellform, Schreibraum, zugelassene Verfahren, Niveau. Lehrerstoff bestimmt die Grenze; ausgeschlossene, doppelte, unleserliche und bewusst nicht ausgewählte Teile mit Grund dokumentieren. Keine unbekannte Seite mit einem anderen Lehrwerk ersetzen.
2. Zeitraum, Schularbeitstermin, gewuenschte Abdeckung, Mischung, Druckprofil und Zeitbasis aus dem Auftrag uebernehmen. Nur offene entscheidende Angaben klären. "2 Stunden üben" nicht stillschweigend mit 2 Stunden inklusive Pause und Besprechung gleichsetzen: aktive Übung oder Gesamtzeit ausdrücklich bezeichnen, falls nötig begründet annehmen. Pausen und freiwillige Reserve getrennt. Zeit ist ein Planungswert, kein Zwang zur Fertigstellung oder Wettbewerb.
3. Aufgabeninventar aus der belegten Quelle aufbauen. Pro Familie mehrere echte Bearbeitungsformen und neue Zahlen/Figuren/Situationen erzeugen, sofern aus der Vorlage passend. Zahlenraum, Schreibweise und erlernte Rechenverfahren erhalten. Bei "komplett gemischt" nach Möglichkeit alle vereinbarten Themen täglich, unterschiedliche Formen im Tageswechsel und auf Blattebene. Nicht jeden Tag das gleiche Raster von 12 Blöcken umsortieren. Wiederkehrende Kernkompetenzen bewusst wiederholen; neue Denkhandlung/ Darstellung oder tatsächlich gezielte Wiederholung belegen.
4. Jede geforderte nummerierte Familie mit neuen Aufgaben-IDs verknüpfen. Pflichtstoff niemals nur auf Reserveblättern verstecken. Für jede bewusst nicht übernommene Familie Grund dokumentieren; fehlende Sichtbarkeit nicht mit Ausschluss gleichsetzen. Anzahl Pflichtfamilien und Abdeckung getrennt von Tages-Themen berichten.
5. Aufgaben/Antworten gemeinsam entwickeln, Fach-Gates durchführen. Dann Zeit-/Abdeckungs-/Mischungsplanung mit `scripts/serienplanung.py` ausführen. Für größere Serien den gemeinsamen Seitenplan und die Produktions-/Sichtkontrollregeln in `serienproduktion-und-pruefung.md` nutzen. Bei Planungsfehlern Kandidaten ergänzen, reale Schreibflächen und Tageszeit umplanen oder transparent kennzeichnen. Nicht ungeprüfte Aufgaben nur zur Zeitfüllung einsetzen.
6. Optional nach bearbeiteten Blättern gezielte nächste Varianten; bei Probeschularbeit separater Modus und ggf. eigene Elternunterlage. Elternkontrolle ohne Note, Rangliste, Persönlichkeitsurteil oder Zeitdruck. Kein automatischer dauerhafter Eintrag persönlicher Schülerdaten.

## Vielfalt nach Aufgabenfamilie

Nur nutzen, soweit vom Stoff und der tatsächlichen Schulvorlage gedeckt. Die Liste ist ein Designkatalog, kein verpflichtender neuer Stoff. Andere Fächer nach derselben Logik: z. B. bei Deutsch Textstelle finden, Reihenfolge legen, eigene Formulierung, wörtliche Rede, Korrektur – entsprechend dem Lernziel; Englisch Bildzuordnung, Wortlücke, kurzer Dialog, Satzbildung. Nicht eine Übungsform bloß anders dekorieren.

| Familie | Mögliche wechselnde Bearbeitungsformen |
|---|---|
| Addition/Subtraktion | Schriftlich mit Überträgen/Entbündeln; Rechenpäckchen; ergänzende Ziffern; Zahlenmauer; begründeter Fehlercheck; Umkehraufgabe |
| Multiplikation/Division | Schulische schriftliche Verfahren; verwandte Rechnungen; Lücken; Probe; kleine Sachanwendung; fehlerhafte Zwischenschritte (Quotientennullen, Übertrag). Divisionslösungen stets vollständiges vertikales Verfahren gemäß Spezialreferenz. |
| Runden | Rundungstabelle; markierter Zahlenstrahl; passende Ergebniskarten bzw. Farbrätsel; Rundungsgrenzen; R/F und Korrektur. Keine neuen Rundungsverfahren. |
| Orientierung | Stellenwerttafel; Ziffernkarten; Nachbarzahlen/-zehner/-hunderter/-tausender; Sortieren; Zahlenstrich/Zoom; wechselnde Folgen und Schritte |
| Masse/andere Größen | Umrechnung, gemischte Einheiten, Vergleich, fehlende Menge, Gleichwertigkeitskarten, Anwendung. Exakte Grundeinheit. |
| Zahlenrätsel | Fachwort-Auftrag; Rechenkette; unbekannter Ausgangswert; mehrere passende Lösungen mit eindeutigem Kriterium |
| Sachaufgaben | Wechselnde gesuchte Größe und sinnvolle Handlung; Frage, Rechnung und Antwort mit Platz; Daten aus Tabelle/Diagramm, soweit gelernt. |
| Fehlerdetektiv | Sichtbarer falscher Rechenweg, richtige Rechnung, Fehlerart; richtige Beispiele nur bei ausdrücklich passendem R/F-Auftrag. |
| Würfel | Bauplan aus Gebäude, Gebäude aus Plan (zeichnerisch), Würfelanzahl, Würfeltreppe, Vergleich; Grundrissorientierung und Verdeckung prüfen. |
| Spiegelung | Vertikal, horizontal, diagonal, zwei Achsen nur gemäß Quelle; Kontur oder Farb-/Musterraster; kein Hilfsmittel, wenn Lehrkraft es ausschließt. |
| Diagramme | Lesen und beantworten; aus Tabelle zeichnen; fehlende Säule ergänzen; Vergleich; wechselnde Achsenskala/Einheit nach Vorlagen. |

## Strukturierte Datenbasis und Ausführung

`serienplanung.py` verarbeitet UTF-8-JSON. Minimalmodell (synthetische Einträge, keine Buchreferenz):

```json
{
  "mode": "training",
  "exam_date": "2026-01-03",
  "daily_topics": ["Runden"],
  "minimum_forms": {"Runden": 1},
  "requirements": [{"id":"SYN-1","topic":"Runden","status":"required"}],
  "tasks": [{"id":"T1","topic":"Runden","family":"Runden","form":"Tabelle",
    "source_ids":["SYN-1"],"semantic_key":"round:3648:100",
    "instruction":"Runde auf Hunderter.","problem":{"numbers":[3648],"bases":[100]},
    "solution":[[3600]],"work":{"items":1,"steps":1,"written_chars":4,"drawing_actions":0},
    "renderer":"rounding_table","height_mm":55}],
  "days":[{"date":"2026-01-01","target_minutes":1,"time_basis":"active",
    "break_minutes":0,"review_minutes":0,"blocks":[["T1"]],"reserve":[]}]
}
```

- `requirements` enthält Pflicht (`required`), optional (`optional`), ausgeschlossen (`excluded`) und unleserlich (`unreadable`); außer `required` ist `reason` Pflicht. Reale IDs enthalten eine eindeutige Quellen-/Seiten-/Teilauftragskennung; `source_ids` dürfen nur Pflicht-/optionale Aufgaben desselben primären Themas verknüpfen. Für eine fachübergreifende Aufgabe ggf. Teilaufträge getrennt modellieren. Die fachliche Gleichwertigkeit wird vom Autor belegt, nicht aus ähnlichen Labels abgeleitet.
- `semantic_key` normalisiert Lernhandlung und Eingaben unabhängig von zufälliger ID, bloßer Umbenennung und Layout. Zusätzlich wird gleicher `topic`+`problem`-Inhalt automatisch geprüft. Äquivalente Aufgaben in unterschiedlich strukturierten Daten benötigen eine fachlich normalisierte Kennung. Bewusste Wiederholung an anderem Tag: `repeat_reason`; nicht als neue Vielfalt rechnen. Gleiche Aufgabe am selben Tag ist unzulässig. Mindestformen je Familie aus real verfügbaren Vorlagen festlegen; nicht künstlich erhöhen.
- `daily_topics` bezeichnet tatsächlich täglich verlangte Themen; leer ist zulässig bei Schwerpunktplanung. `minimum_forms` ist serienweit. Auf Tagesebene werden wiederholte Formmengen zusätzlich gewarnt. Dieselbe Lernhandlung nicht durch wechselnde Namen als neue Form tarnen.
- `work` sind tatsächliche Teilaufgaben, gedankliche/Rechenschritte, geschätzte geschriebene Zeichen und Zeichenschritte. Keine erfundenen Zählwerte für ein Wunschbudget. Standard-Richtwerte in Sekunden: 20 je Teilaufgabe (Lesen/Ansatz), 25 je Rechenschritt, 2 je geschriebenem Zeichen, 25 je Zeichenhandlung. Das sind unkalibrierte Entwurfsannahmen, keine gemessenen Kinderzeiten. `rates` kann alle vier Werte ersetzen; `pace` skaliert alle. `calibrate()` bestimmt den Median aus mindestens drei vergleichbaren abgeschlossenen aktiven Zeitbeobachtungen (Messung ohne Pause, keine unvollendeten Aufgaben); Bandbreite und Stichprobe nennen. Keine Geschwindigkeit als Leistungsbewertung.
- `time_basis`: `active` bedeutet Ziel reine aktive Übung; bei `total` werden `break_minutes` und `review_minutes` abgezogen. Reserve ist immer außerhalb des Pflichtbudgets. Planungswarnung unter 75 %, harter Fehler über 115 % des geschätzten aktiven Ziels; keine kindbezogene Deadline, Überforderung/Frust erlaubt kürzere Übung. Diese Schwellen sind technische Heuristik und können bei unpassendem Auftrag transparent umgeplant werden, keine pädagogische Norm.
- `blocks` ist die Reihenfolge der Aufgaben-ID-Listen; `reserve` optionale IDs. `block_count` und `reserve_count` für automatische Planung. `focus_weights` für freiwillige gezielte Wiederholung. Für automatisches Planen zuerst einen tatsächlich geprüften größeren Kandidatenpool erstellen. Greedy-Verfahren bevorzugt unbedeckte Quellen, neue Formen, unterschiedliche Vorformen und Fokus, reserviert Kandidaten für spätere Pflicht-Themen; nicht global optimal. Wenn keine zulässige Planung entsteht, fachlich umplanen; niemals fehlende Abdeckung verschweigen.
- `python scripts/serienplanung.py plan.json --report stoffabdeckung.json` validiert einen vorhandenen Plan. `python scripts/serienplanung.py kandidaten.json --plan --out-plan plan.json --report stoffabdeckung.json` plant und prüft. Exit 1 oder `ok:false`: nicht als vollständig freigeben. Report enthält die Quellenmatrix inklusive Reserve, Zeiten, Formen, Warnungen und Modellhash.
- Vollständige Arbeitsdaten lokal im aktuellen Auftrag halten; keine Schülerdaten in Skill, Github oder Dauerlog. User erhält bei Bedarf Matrix und Prüfprotokoll getrennt vom Kinderblatt. Planungs-Gate ersetzt keine inhaltliche Rechen-, Sprach- und Grafikprüfung.

## Probeschularbeit (eigener Modus)

Nur auf Wunsch oder in vereinbarter Trainingsfolge zusätzlich erstellen, nicht heimlich den letzten normalen Tag ersetzen. `mode: "simulation"`: eigener Satz neuer Aufgaben, ein Datum vor dem echten Prüfungstermin, ein aktiver Block, keine Reserve, keine Lösungshinweise (`hint:true` wird abgewiesen). Schriftliche Verfahren, Hilfsmittel, Zeit, Umfang und gegebenenfalls Bewertung nur nach belegter Lehrervorgabe; fehlt sie, ausdrücklich als Übungssimulation kennzeichnen und keine amtliche Dauer/Notenskala behaupten. Besprechung und freiwillige Pause außerhalb der simulierten Arbeitszeit; bei Belastung sofort unterbrechen. Einen vollständigen Prüfungsbogen mit getrennten Lösungen und auf Wunsch erwachsenenbezogener Checkliste erstellen. Keine Note aus frei erfundenen Punkten.
