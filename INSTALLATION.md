# Installation und Nutzung

## Voraussetzungen

Eine KI-Umgebung mit Unterstützung für Skills bzw. wiederverwendbare Anweisungen, Bild-/PDF-Verarbeitung, Python und PDF-Erzeugung. Für die automatisierten PDF-Tests werden ReportLab und PyMuPDF benötigt. Der Skill ist kein eigenständiges Programm und stellt keine eigene KI oder Bildbearbeitung bereit.

## In ChatGPT

1. Unter [GitHub-Releases](https://github.com/zunami/arbeitsblatt-generator-skill/releases/latest) die Datei `skill.zip` unter **Assets** laden, nicht das automatisch erzeugte Quellcode-ZIP.
2. Die Datei `SHA256SUMS` herunterladen und den Hash des ZIP prüfen, z. B. unter Linux/macOS `sha256sum skill.zip` (macOS alternativ `shasum -a 256 skill.zip`), in PowerShell `Get-FileHash skill.zip -Algorithm SHA256`.
3. Das Paket über die tatsächlich verfügbare Skill-Verwaltung hochladen und deren Bestätigung prüfen. Die [OpenAI-Anleitung](https://help.openai.com/de-de/articles/20001066-skills-in-chatgpt) beschreibt den Produktweg; Menüs und Verfügbarkeit hängen von Konto und Plattform ab.
4. Neuen Chat mit ausgewähltem Skill und einem selbst erstellten kleinen Beispiel testen.

## Andere Agenten und Versionswechsel

Die Kompatibilität der jeweiligen Plattform mit `SKILL.md`, Referenzen, Skripten und Werkzeugen vorab prüfen. Eine ZIP-Bereitstellung bedeutet weder Installation noch automatische Aktualisierung. Vor einem Update berechtigte eigene Anpassungen sichern und anhand der Plattformverwaltung kontrollieren, welche Version tatsächlich geladen wird. Zurückgezogene Releases nicht erneut öffentlich verteilen.

## Sicher ausprobieren

Eigenes kleines, synthetisches Beispiel verwenden. Vorlagen nur bei ausreichender Berechtigung im konkreten privaten Kontext analysieren, unnötige personenbezogene Informationen entfernen. Aus Aufgaben und Lösungen dieselben Daten verwenden; Fach- und Sichtprüfung durchführen. Datenschutz, Rechte und Produktgrenzen beachten.

Für lokale Entwicklerprüfungen: Python 3.13.5, `pip install reportlab==4.4.9 PyMuPDF==1.26.7`, dann `python tools/pruefen.py`. Dieser Entwicklungsweg installiert den Skill nicht automatisch in einer KI-Plattform.
