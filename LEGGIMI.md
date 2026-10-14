# Tesori della Collana

App dei Tesori per il Manuale dei Tesori v2.7.1 (database v1.2): tesori casuali per livello del gruppo o per grado (composizione, parti di potenziamento, rimandi alle sotto-tabelle risolti in automatico), equipaggiamento di partenza (Cap. 4), mercato (Cap. 1), consultazione del database, pergamene con le liste degli incantesimi del Vol. 2, storico dei risultati.

## Come si aggiorna
1. Database: `sorgenti/tesori_db_v1.json` è quello della fase 4 (non si tocca a mano).
   `python3 sorgenti/aggiorna_db_pergamene.py` → `sorgenti/tesori_db_v1.1.json` (pergamene per grado B2, composizione K9, segnalazioni K6–K9).
   `python3 sorgenti/aggiorna_db_v12.py` → `sorgenti/tesori_db_v1.2.json` (quello usato dall'app): allineamento al Manuale dei Tesori v2.7.1 e al Vol. 3 2.5.5, letti da `sorgenti/docx/` (`Tesori_v2.7.1_correzioni_design_v1.md`, «Da allineare nell'app»).
2. Liste degli incantesimi: `python3 sorgenti/parse_incantesimi.py` legge le «Lista degli Incantesimi da …» di `sorgenti/docx/Vol. 2 - Classi 2.5.9.docx` (colonne mappate con gridSpan) → `sorgenti/incantesimi.json`. Per un Vol. 2 nuovo basta sostituire il docx e cambiare il nome nello script.
3. Test del motore: `node sorgenti/test_motore.js` (devono passare tutti).
4. Pagina: `python3 sorgenti/build.py [versione_web.html]` → `www/index.html` (font locali, offline); il parametro facoltativo scrive anche la versione con i font di Google (quella pubblicata come artifact).

## File
- `sorgenti/motore.js`: tutti gli algoritmi di tiro (funzioni pure, dado sostituibile).
- `sorgenti/template.html`: interfaccia (5 schede).
- `Tesori_app_design_v1.md`: decisioni A–E, fa fede.

## Versioni native
- Android: Capacitor (`android/`, `capacitor.config.json`, `package.json`); workflow `.github/workflows/apk.yml` → Release `v1.0.N` con `Tesori-N.apk`.
- Windows: Electron (`desktop/`); workflow `windows.yml` → Release `win-1.0.N` (portatile e installazione).
- Icone e splash: `python3 sorgenti/icone.py`. Prima di ogni `node`: `export NODE_PATH=$(npm root -g)`.
- Il PDF su Android usa Filesystem (cache) + Share; nel browser scarica il file.
