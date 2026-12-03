# Fehlerdetektive, bearbeitete Arbeitsblätter und adaptive Übungen (0.1.7)

## Zwei klar getrennte Modi

**Synthetische Fehleraufgabe:** konstruiere einen bewusst falschen Rechenweg, nicht einen angeblichen Schülerfehler. `scripts/fehlertraining.py` erzeugt und prüft vier Mechanismen: vergessene Überträge bei Addition, stellenweise Subtraktion ohne Entbündeln, vergessene Überträge bei einstelliger Multiplikation, ausgelassene Quotientennull bei schriftlicher Division. `simulate(kind,a,b,maximum=10000)` bzw. `python scripts/fehlertraining.py add_missing_carry 287 546` liefert Aufgabe, falschen Wert, tatsächlich simulierte Zwischenschritte, richtigen Wert und Erklärung. Unpassende Operanden (Fehler verändert Ergebnis nicht), außerhalb des gewählten Zahlenraums oder ungültiger Divisor werden abgewiesen. Drucke den fehlerhaften Ablauf so, dass die Fehlerart aus den sichtbaren Zwischenschritten nachvollziehbar wird. Ein falsches Endergebnis kann mehrere Ursachen haben; niemals ausschließlich daraus einen eindeutigen Fehlermechanismus verlangen. Richtige Rechnung und Erklärung getrennt; Platz für beides. Bei Division korrekten Rechenweg mit Pflicht-Renderer zeigen, nicht nur den Quotienten. Weitere Mechanismen wie falsche Rundungsgrenze, Stellenwertvertauschung, Maßeinheiten, Rechenzeichenwahl fachbezogen ergänzen und mit positiver, Grenz- und Gegenprobe testen. Keine bisher nicht gelernte Methode einführen.

**Beobachtung echter bearbeiteter Übungen:** Fotos/PDFs/Antworten im aktuellen Gespräch auswerten, nicht als langfristiges Schülerprofil speichern. Drucktext, Schülereintrag, Lehrkraftkorrektur trennen. Aufgabenidentität und Lösung aus passender Datenbasis verifizieren; unleserliche Einträge nicht raten. Eintrag als `correct`, `incorrect`, `unclear` oder `not_attempted` klassifizieren. `not_attempted` und `unclear` sind keine Fehler. Konkrete beobachtete erste Stolperstelle beschreiben. Ursache nur bei sichtbarem Rechenweg ausreichend belegt als beobachteten Mechanismus einordnen; ansonsten mehrere plausible Erklärungen offenhalten und ggf. eine kurze, leichter zugängliche Prüfübung anbieten. Keine Lernstörungsdiagnose, Persönlichkeitsbewertung, erfundene Noten oder Vergleiche. Selbstständig gelungene Schritte konkret würdigen. Bei Frust Pausen und Gespräch mit erwachsener Vertrauensperson ermöglichen.

## Beobachtungsmodell und Priorität

`adaptive_priorities(observations, allowed_families)` aus `scripts/fehlertraining.py` verwendet nur aktuelle pseudonyme Aufgabenbeobachtungen, z. B.:

```json
[{"observation_id":"T2-a","family":"Addition","status":"incorrect",
  "confirmed_mechanism":"add_missing_carry","evidence_kind":"visible_steps",
  "evidence":"Zehnerspalte wurde ohne vorherigen Übertrag addiert."},
 {"observation_id":"T2-b","family":"Addition","status":"not_attempted"}]
```

- Jede ID einmal. Nur erlaubte Stofffamilien; bei `confirmed_mechanism` muss `status:incorrect`, `evidence_kind:visible_steps` und eine konkrete Belegnotiz vorhanden sein. Das Skript prüft den Datenvertrag, nicht die tatsächliche Beweisqualität des Fotos: fachlich und visuell verifizieren.
- Beobachtungsbericht unterscheidet korrekte, fehlerhafte, unklare und offene Aufgaben, nennt die Anzahl auswertbarer Versuche und bestätigte Mechanismen. Gewichtung `min(4, 2 * Fehleranzahl)` ist transparente Planungsheuristik, keine Diagnose und keine allgemeine Leistungskennzahl. Bei unklaren Aufgaben lieber Verständnis prüfen. Ein einzelner Fehler ist kein stabiler Befund. Keine personenbezogenen Namen, Fotos, Originalantworten in den Skill aufnehmen.
- `focus_weights` in den Serienplan übergeben. Neue passende Variante auswählen, nicht einfach das alte Blatt wiederholen. Verpflichtende Lehrerstoffabdeckung und Zeitgrenzen haben Vorrang. Mehr als eine wiederholte gleiche Methode nur mit Lernzweck. Bei passender Rückmeldung zuerst eine leichter zugängliche Aufgabe mit erlaubter Hilfe, dann eine selbstständige Transferaufgabe. Hilfegrad im Modell notieren (`hint` in der Simulation nicht zulässig).
- Für Deutsch und Englisch analog beobachtete Sprach-/Lese-/Schreibhandlung einordnen und zulässige alternative Antworten beachten. Kein arithmetischer Fehlertyp auf sprachliche Aufgaben übertragen. Fehlerauswertung fachbezogen und kindgerecht; Erwachsenenbericht fokussiert auf konkrete Aufgabe, hilfreiche Methode, nächsten Schritt.
