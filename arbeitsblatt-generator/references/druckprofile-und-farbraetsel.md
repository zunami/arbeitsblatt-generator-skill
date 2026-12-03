# Druckprofile, Farbsemantik und Farbrätsel

## Auswahl bei jedem neuen Arbeitsauftrag

- Drei zulässige Profile: `sw` = Schwarz-Weiß (nur schwarze/weiße Flächen, Striche, Muster; keine Graufüllungen), `grau` = Graustufen (neutralgraue Flächen und Linien, Muster bei Bedeutungsunterschieden), `farbe` = Farbdruck (gezielte, druckfreundliche Farbflächen, dunkler Text). A4 bleibt unverändert Standard. Nutzerwahl und bereits geklärte Sitzungsvorgaben haben Vorrang. Nicht bei jeder Aufgabe erneut fragen.
- Wenn keine Wahl vorliegt: reine Rechnung/Text → `sw`, dezent getönte Tabellen/Bilder ohne zwingende Farbsemantik → `grau`, farbgebundene Rätsel/Flächen/Diagramme/Körperansichten → `farbe`. Benenne die automatische Wahl kurz; biete Alternativprofil an, wenn nützlich. Nur nachfragen, wenn die Druckmöglichkeit entscheidend ist und ein alternatives Profil die Lernhandlung verändern würde. Bei ausdrücklich gewünschter Ausgabe in mehreren Profilen identische Aufgabenparameter, Reihenfolge und Lösungsdaten verwenden; Profil im Dateinamen kennzeichnen.
- Originalgetreue Bereinigung: erhaltene Druckfarben standardmäßig bewahren, außer ein Druckprofil wurde verlangt. In einem Foto nicht automatisch farbige Druckinformation oder Lehrerhilfen löschen. Verlorene Bedeutung beim Umwandeln nicht stillschweigend neu erfinden; ggf. unveränderte farbige Kopie empfehlen oder klar als neu gestaltete, gleichwertige Übung kennzeichnen.
- `sw` darf zum Ausmalen mit Farbstiften vorgesehen sein: Farbnamen, Legende und leere Konturen sind dann gedruckt, aber Kinder färben selbst. Wenn Farbe selbst der abzufragende visuelle Reiz ist (z. B. „Welche Farbe siehst du?“), ist nur Farbdruck gleichwertig. Nicht behaupten, dass Schraffuren in diesem Sonderfall dasselbe Lernziel prüfen.

## Datenmodell: Farbe ist nicht die Lösung

Pro grafischer Aufgabe die Rollen und Sichtbarkeit separat speichern:

| Feld | Inhalt |
|---|---|
| `profile` | sw / grau / farbe |
| `category_id` | Stabiler semantischer Schlüssel, z. B. `red`, `blue`, `interval_C`, `part_X` |
| `role` | `given` (vorgegebenes Datum), `instruction` (Arbeitsauftrag/Legende), `example` (ausdrücklich vorgefüllt), `answer` (vom Kind zu ergänzen), `decor` (entbehrlich) |
| `style` | Profilabhängige Farbe, Muster, eindeutige Kurzkennung; niemals aus der zufälligen Objektposition ableiten |
| `geometry` | Gemeinsame Koordinaten, Zellmengen, Maße, Sektorwinkel oder Datenwerte |
| `answer` | Exakte Lösung/zulässige Alternativen, ausschließlich in Lösungsfassung sichtbar |

Erst Aufgabenmodell ohne grafische Gestaltung prüfen, dann aus diesem Modell beide PDFs und ggf. alle Profilvarianten ableiten. Vorgegebene Farben dürfen eine Relation darstellen; Antwortfarben dürfen nicht versehentlich als Datum mitgedruckt werden. Ausnahme: deutlich markiertes, bewusst gelöstes Beispiel. Farbkarten, Ergebnisstreifen, Reihen, Buchstaben und Operatoren so trennen, dass nicht allein aus Nachbarschaft oder Farbähnlichkeit die gesuchte Lösung ersichtlich wird.

## Farbgestaltung und Druckbarkeit

- Schwarz/Weiß: schwarze Kontur auf weißem Grund, eindeutige wiederholbare Muster (diagonal, rückdiagonal, horizontal, vertikal, Punkte, Kreuz) plus Kennung/Legende bei kleinen Elementen. Keine Füllung mit Grauwert. Ziffernraster mit dünnen schwarzen Linien statt blassem Raster. Kein schwarzer Block unter schwarzer Schrift.
- Grau: unterscheidbare Graustufen, etwa 15/30/50/65 % Schwarz als Startwerte; bei mehr als wenigen Klassen oder geringer Flächengröße zusätzlich Kennung bzw. Muster. Text immer gut lesbar, nötigenfalls weiße Labelinsel. Teste tatsächlichen Graudruck bzw. gerenderte Graudarstellung.
- Farbe: semantische Kategorien mit eindeutigen Farbtönen und bei Bedarf zweitem Unterscheidungsmerkmal. Gedämpfte Flächenfarben für Karten und Figuren; kräftigere Markierungen nur dort, wo sie Information transportieren. Keine vollflächig tintenintensiven Hintergründe, keine rein dekorativen Seitenrahmen. Nicht Rot/Grün als einziges richtig/falsch-Signal nutzen. Farbe nicht ausschließlich zur Darstellung der Schwierigkeit.
- Stellenwertspalten mit Buchstaben kennzeichnen. Farbcodes je Auftrag unabhängig wählen, zum Beispiel E blau, Z orange, H violett, T grün. Unterscheidbarkeit und Legende prüfen; keine feste fremde Farbkomposition übernehmen.
- Abmessungen, Seitenlayout, Grafikposition, Aufgaben-IDs und Lösungsdaten unabhängig vom Profil lassen. Nur falls die Legende mehr Platz braucht, Block neu messen und beide Fassungen gleich umplanen. Bewusst leere Felder in allen Profilen unbefüllt lassen. Bei farbigen Flächen ausreichend Kontrast der Grenzlinien und Zahlenfelder sichern; Schrift nicht auf enges Muster drucken.
- `scripts/druckprofile.py` stellt eine deterministische Palette, Muster/Kurzkennungen, Rechteck-/Zell-, Sektor- und Legendenzeichnung bereit. Für neue Formen denselben Kategorienvertrag verwenden; nicht ein beliebiges RGB-Bild nachträglich pauschal entsättigen. Ein S/W-Export eines vorhandenen Farb-PDF ist nur zulässig, wenn Semantik, Kontrast und Aufgabenhandlung anschließend separat geprüft werden.

## Farbrätsel und visuelle Aufgabenfamilien

1. **Rechne und ordne einer Farbe zu:** eindeutige, nicht überlappende Ergebnisintervalle (z. B. 100–199, 200–299, 300–399 für ganze Zahlen), Grenzwerte und Abdeckung prüfen. Intervallleiste maßstäblich, Legende über/unter der Leiste; bei jeder Aufgabe rechts ein leeres Farb-/Musterfeld. Eigene Rechnung zu gegebenem Zielfeld als zweite Handlung. In SW: „Schreibe die passende Kennung oder schraffiere das Feld“; mit Farbstiften: Originalhandlung „Male an“ erhalten. Grenzfälle testen.
2. **Paarfärben:** zwei getrennte, gemischte Kartenreihen mit äquivalenten Zahlen, Stellenwerten, Einheiten, Zeitspannen, Gewichtssituationen oder Rechnungen. Beide Partner neutral lassen; nur Legende/Farbstifthinweis darf farbig sein. Bei gewünschter 1:1-Zuordnung alle Bijektionen prüfen, doppelte Werte vermeiden. Bei mehrfach gleichwertigen Karten Gruppenaufgabe formulieren. SW: gleiches Symbol/Buchstabe je Paar selbst eintragen; alternative Verbindungslinie nur wenn Ausfüllform passt.
3. **Rechenbild / Malrätsel:** Jede Teilfläche hat eine lesbare Aufgabe oder Kennung; Lösung wird durch ein eindeutiges Schlüsselverzeichnis in eine Farbe übersetzt. Bild als neu erstelltes geometrisches Raster oder Vektorregionen, keine kopierten Verlagsfiguren. Bei geheimem Bild die fertigen Farben, Legendenfolge und Antwortschlüssel nicht im Kinderblatt verraten. Prüfe jede Aufgabe, lückenlose disjunkte Zellmenge, Ergebnis→Kategorie, ausreichend Platz für handschriftliche Rechnung. SW-Musteralternative muss vorgebbare Kategorien statt verräterischer Vorfüllung nutzen; Ausmalen mit Farbstiften bleibt möglich.
4. **Farbige Mosaike und Bruchteile:** vorgegebene farbige Zellen sind Daten; Zähler je Kategorie aus gleich großen Flächen, Nenner aus Gesamtfläche; Summe der Anteile = 1. Bei ungleichen Teilflächen geometrische Flächen statt Teilanzahl verwenden. Einfarbige Bruchbemalung: nur Teilungslinien im Kinderblatt und vorgegebener Bruch. Farbige Antwortfelder erst nach der Lösung füllen, im Kinderblatt kleine Farblegende + leere Bruchfelder.
5. **Farben in Diagrammen:** Strichliste, Streifendiagramm, Balken- oder Säulendiagramm aus derselben Datentabelle. Anzahl Streifenzellen = Summe der Häufigkeiten; gleiche Kategorie überall gleich codiert; vorgegebene Teilfüllung nur als explizites Beispiel. Bei Diagrammaufgaben fehlende Balken nicht durch gleiche Flächen oder unsichtbare Antwortfarbe verraten. Kategorien und Einheiten beschriften.
6. **Farbige Körper, Netze, Ansichten, Spiegelbilder:** konstante Objekt-/Flächenidentität und Blickrichtung. Kinder zeichnen/färben das leere Ansichts- oder Spiegelraster; Lösung aus transformiertem Modell. Bei Würfel-/Quadernetzen Faltorientierung, gegenüberliegende Seiten und Passung prüfen. Farbkategorien in SW/Grau durch eindeutige Flächenkennungen und/oder Muster erhalten, nicht aus ähnlichen Grauwerten erraten lassen.
7. **Glücksräder:** gleich große Sektoren oder ausdrücklich unterschiedliche Winkelanteile aus Modell. Identische Kategoriecodes je Rad, Auswertung der günstigen Sektoren/Winkel, Gleichstände zulassen. Bei Farbrad ohne Farbdruck Auftrag auf Kennungen umschreiben („R gewinnt“), nicht unverändert „Gelb gewinnt“ schreiben, wenn kein Gelb gedruckt ist. Bei farbigen Feldern Kennung zusätzlich möglich; für echten Farbdruck Farben klar unterscheidbar.
8. **Fehlerkarten und Zahlengruppen:** Farbfelder mit Buchstaben oder Fachbegriff, nicht farbiger Haken als Lösung. Farbgruppen dienen z. B. Faktorrollen oder Rechenvorteilen; in SW klar beschriftete Gruppen/Karten verwenden. Schülerkorrekturen nicht kopieren.

## Freigabe je Profil

Vor Freigabe jedes tatsächlich ausgelieferte Aufgaben-/Lösungs-PDF vollständig rendern. Prüfen: (1) richtige Profilwahl und Farbräume, (2) dieselbe geometrische Aufgabe/Parameter, (3) in Kinderfassung keine verräterischen Antwortfarben, (4) jede Informationskategorie ohne Raten unterscheidbar, (5) klare Legende, (6) alle Farbrätsel rechnerisch gelöst und unabhängig gegengeprüft, (7) ausreichender Schreibraum und unüberdeckte Konturen. Prüfe bei Farbrätseln zusätzlich die Umsetzbarkeit mit üblichen Buntstiften; Schwarz-Weiß-Bild zum selbst Ausmalen ist ein eigener, gültiger Modus. Eine einfache Graustufenkonvertierung besteht diese Prüfung nicht automatisch.

## Ausführbare Beispiele

`python scripts/mathe_farbbeispiel.py --out-dir <Ordner> --profile alle` erzeugt synthetische, identisch parametrierte Prüfbeispiele für die drei Profile und getrennte Lösungen. Diese Beispiele sind ein Renderer-/Regressionsmuster, keine vollständige Schularbeit oder Wiederveröffentlichung des Schulbuchs. Bei eigenen Arbeitsblättern neue Aufgabenparameter wählen und alle visuellen Prüfpflichten beibehalten.


## Freie Farben und Muster

Vorgegebene Muster von selbst gewählten Antwortfarben trennen. Schwarze Muster dürfen auch im Farbprofil als Information dienen. Beim freien Kopieren nur die geforderte Geometrie bewerten; bei Spiegelungen genau die verlangte Form und gegebenenfalls die ausdrücklich vorgegebene Farbzuordnung prüfen. Eigene Muster aus logischen Koordinaten erzeugen.
