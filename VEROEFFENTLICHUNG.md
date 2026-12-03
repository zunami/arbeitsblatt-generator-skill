# Veröffentlichung

1. Eigenständigen öffentlichen Dateibaum mit geprüftem Herkunfts- und Rechteinventar bilden; private Quelle, Transportdatei und interne Prüfevidenz außerhalb halten. Jede Datei und jedes Archivmitglied prüfen. Bei unklarer Berechtigung zurückhalten.
2. Version, Dokumentation, Release-Text und Workflows konsistent aktualisieren. Fachtests, Strukturprüfung und reproduzierbaren Paketbau durchführen.
3. Exakte Dateipfade, Bytewerte, SHA-256/Git-Blob, Zielrepository, Titel, Beschreibung, beide Release-Assets, Workflow und erlaubte Bereinigung zur ausdrücklichen Freigabe vorlegen. Ein allgemeines Projekt-OK reicht nicht.
4. Ausschließlich freigegebene Dateien auf `main` übernehmen; CI und vollständige Paketgleichheit verifizieren. Den regulären Release `Version X.Y.Z` mit Tag, `skill.zip` und `SHA256SUMS` nur nach konkreter Freigabe erstellen. Der manuelle Workflow `release.yml` dient ausdrücklich freigegebenen Versionen. Ein eng begrenzter einmaliger Push-Workflow ist nur mit eigener exakter Freigabe zulässig.
5. Release-Text, Tag, Assets, Prüfsummen, CI und Latest unabhängig kontrollieren; nur den eigenen genehmigten temporären Workflow entfernen. Frühere Releases, Tags und Historie nicht ohne konkrete Freigabe verändern.

Der öffentliche Stand ist nicht automatisch der private oder installierte Stand. Technische Tests und ein Lizenzhinweis sind keine juristische Freigabe. Alte Git-Objekte und Kopien können nach Rücknahme weiter bestehen. Bei Rechtezweifeln Veröffentlichungen zurückhalten und fachkundig prüfen lassen.
