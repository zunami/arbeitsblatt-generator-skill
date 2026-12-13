# Arbeitsblatt-Generator Skill

Version **0.1.9** · öffentliche Ausgabe · Erprobungsfassung für Österreich

Der Arbeitsblatt-Generator ist ein deutschsprachiger Skill für eine geeignete KI-Umgebung. Er hilft beim Entwerfen neuer A4-Lernübungen und bei deren fachlicher und visueller Kontrolle. Das Projekt ist kein Schulbuch, keine Sammlung fremder Unterrichtsseiten, kein eigenständiges Programm und kein offiziell zugelassenes Lehrmittel.

## Funktionen

- Mathematik mit Schwerpunkt auf dem österreichischen Schulkontext: Rechenaufgaben, vollständige schriftliche Division, Zahlenraum, Größen, Geometrie, Farb- und Musterrätsel, Zahlenstrahlen, Diagramme, Würfelmodelle und grafische Prüfverfahren.
- Deutsch und Englisch: allgemeine Lese-, Sprach-, Schreib- und Zuordnungsformen, zum Beispiel Fabeln, Nacherzählungen und wörtliche Rede. Deutsch umfasst zusätzlich Adjektivflexion, Fallfrageproben, Personalpronomen, Satzzeichen und Zeitformwechsel mit begrenzten automatisierten Sprachprüfungen. Diese Fachbereiche sind noch nicht ausreichend praktisch erprobt.
- Einzelblätter, thematische oder vollständig gemischte Serien, Probeschularbeit, Zeit-/Stoffabdeckung, getrennte Lösungen und gezielte Folgeübungen auf Basis beobachtbarer Fehler.
- Druckprofile Schwarz-Weiß, Grau und Farbe mit funktionalen Kennungen und eigenständig entworfenen Vektorgrafiken.
- Textunabhängige Blankoformate nach Bedarf neu erstellen. Bereinigung handschriftlicher Einträge nur bei ausreichender Berechtigung und unveränderten Quellen-/Rechtehinweisen; bei nicht rekonstruierbarem Originaldruck Grenzen melden.

Für einen individuellen berechtigten Auftrag können Vorlagen als Hinweis auf Lernziel, Niveau, Notation und Arbeitsform dienen. Neue Aufgaben, Texte, Zahlen, Figuren, Auswahl und Seitenanordnung müssen eigenständig entwickelt werden. Konkrete Vorlagenregister und private Lernunterlagen werden nicht Bestandteil der öffentlichen Ausgabe.

## Installation

Unter [Releases](https://github.com/zunami/arbeitsblatt-generator-skill/releases) die Datei **skill.zip** unter Assets herunterladen; `SHA256SUMS` enthält die SHA-256-Prüfsumme. Die automatisch angebotene Quellcode-ZIP ist nicht das installierbare Paket. Die Plattform muss die Installation unterstützen. Ein neuer Release aktualisiert eine bestehende Installation nicht automatisch.

Siehe [INSTALLATION.md](INSTALLATION.md) für Voraussetzungen und Prüfhinweise.

## Beispiele für eigene Aufträge

- „Erstelle zwei neue A4-Übungsblätter mit getrennten Lösungen zur schriftlichen Division mit Rest. Verwende ein ausreichend großes Kästchenraster.“
- „Plane eine gemischte Übungsserie aus den von mir genannten Kompetenzen. Nutze selbst entwickelte Aufgaben und kennzeichne die geschätzte Übungszeit.“
- „Erstelle ein eigenes Farbrätsel und eine neue Spiegelaufgabe. Gib Schwarz-Weiß und Farbe mit eindeutiger Legende aus.“

## Technische Entwicklung und Prüfungen

Das Verzeichnis `arbeitsblatt-generator/` enthält Anweisungen, Referenzen, Python-Komponenten und synthetische Tests. Die lokale Prüfung verwendet Python, ReportLab und PyMuPDF. `python tools/pruefen.py` führt Struktur- und Regressionstests aus. `python tools/paket_bauen.py` baut das reproduzierbare ZIP. Die eigens mitgelieferten Komponentenbeispiele werden erst beim Ausführen als PDF erzeugt; im Skill sind keine PDF-Arbeitsblätter enthalten.

Automatisierte Rechen- und Layoutprüfungen decken unterstützte Modelle ab. Sie ersetzen keine vollständige Prüfung aller KI-Ausgaben, keine physische Druckerprobe, keine Rechteprüfung und keine Einzelseiten-Sichtkontrolle. Die praktische Lernwirksamkeit und die Installation auf allen Zielplattformen sind nicht nachgewiesen. Vor dem Üben Aufgaben und Lösungen kontrollieren.

## Öffentliche Ausgabe und Rechte

Private Quellenbestände dürfen nicht ungeprüft weitergegeben werden. Die öffentliche Ausgabe besteht aus allgemeinen Methoden, selbst entwickelten technischen Bausteinen und synthetischen Beispielen. Die MIT-Lizenz gewährt keine Rechte an Schulbüchern, Unterrichtsmaterial anderer oder daraus entstandenen geschützten Zusammenstellungen. Auch neue Zahlen oder neu gezeichnete Seiten machen eine fremde Vorlage nicht automatisch frei. Keine allgemeine rechtliche Unbedenklichkeitsgarantie.

[Rechtliche Hinweise](RECHTLICHES.md) · [Lizenz](LIZENZ.md) · [Datenschutz](DATENSCHUTZ.md) · [Beitragen](BEITRAGEN.md)

[Versionsverlauf](CHANGELOG.md) · [Prüfbericht](PRUEFBERICHT.md) · [Versionierung](VERSIONIERUNG.md) · [Veröffentlichungsablauf](VEROEFFENTLICHUNG.md)

Das Projekt wird von zunami mit Unterstützung von ChatGPT entwickelt. Rückmeldungen mit eigenen anonymisierten Beispielen sind willkommen. Keine verbindlichen Support- oder Lernerfolgszusagen.
