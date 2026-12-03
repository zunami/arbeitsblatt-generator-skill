# Prüfbericht – öffentliche Ausgabe 0.1.8

Prüfgegenstand sind das getrennte Skill-Paket und die wiederverwendbaren technischen Komponenten, nicht ein Schulbuch oder ein konkretes Lehrwerk. Vollständige private Vorlagenregister, frühere vorlagenbezogene Blankoassets und zwei umfangreichere Demoblatt-Anordnungen werden nicht übernommen. Zwei kleine neu entworfene technische Beispiele demonstrieren Farbcodes und Vektorgeometrie. Das einzige grafische Paketasset ist eine neu entworfene SVG-Symbolgrafik; das Paket enthält keine PDF-Arbeitsblätter.

Automatische Skill-Regressionen: 81 Tests, einschließlich 21 Publikationsgate-Regressionen. Zusätzlich Rechentestgruppen und vollständige schriftliche Division mit 1.000 Zufallsfällen, acht Referenzfällen, Render- und Negativprüfungen. Die beiden neuen Komponenten-Demos wurden in Schwarz-Weiß, Grau und Farbe als insgesamt zwölf einseitige Aufgaben-/Lösungsbeispiele ausgeführt; die gerenderten Ausgaben wurden verglichen. Die allgemeinen Fachfunktionen und Prüfmodule bleiben vorhanden.

`python tools/pruefen.py` prüft zusätzlich die Projektstruktur, Version, lokalen Verweise und Projektregressionen. `python tools/paket_bauen.py` erstellt das deterministische Paket. Unabhängige GitHub-CI und Release-Abgleich sind nach Veröffentlichung zu prüfen.

Grenzen: keine vollständige juristische Originalquellen-Gegenprüfung, keine Rechtsgarantie, keine empirische Wirksamkeitsstudie, keine neue physische Druckerprobe, keine vollständige praktische Abnahme aller Aufgabenarten, Bildbereinigungen oder Zielplattforminstallationen. Jede konkrete neue Aufgabe erfordert eigene fachliche und visuelle Kontrolle. Frühere Git-Objekte und externe Kopien sind nicht durch einen Paketbau beseitigt.
