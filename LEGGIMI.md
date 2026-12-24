# Tesori della Collana

App dei Tesori per il Manuale dei Tesori v2.7.3 (database v1.3.1): tesori casuali per livello del gruppo o per grado (composizione, parti di potenziamento, rimandi alle sotto-tabelle risolti in automatico), equipaggiamento di partenza (Cap. 4), mercato (Cap. 1), consultazione del database, pergamene con le liste degli incantesimi del Vol. 4, storico dei risultati.

## Come si aggiorna
1. Database: `sorgenti/tesori_db_v1.json` è quello della fase 4 (non si tocca a mano).
   `python3 sorgenti/aggiorna_db_pergamene.py` → `sorgenti/tesori_db_v1.1.json` (pergamene per grado B2, composizione K9, segnalazioni K6–K9).
   `python3 sorgenti/aggiorna_db_v12.py` → `sorgenti/tesori_db_v1.2.json` (quello usato dall'app): allineamento al Manuale dei Tesori v2.7.1 e al Vol. 3 2.6, letti da `sorgenti/docx/`; in fondo le armi nuove del Vol. 3 e le `CORREZIONI` dei nomi dei talenti secondo il Vol. 5 3.0 (da togliere quando il manuale li corregge) (`Tesori_v2.7.1_correzioni_design_v1.md`, «Da allineare nell'app»).
   `python3 sorgenti/aggiorna_db_v13.py` → `sorgenti/tesori_db_v1.3.json` (dal 21/12/2026 quello usato dall'app): allineamento al Manuale dei Tesori v2.7.2 e, dal 22/12/2026, v2.7.3 (`sorgenti/docx/Manuale_dei_Tesori_v2.7.3.docx`; Tabarda del disincarnato). Rifà sui testi del database le stesse sostituzioni che hanno fatto il manuale 2.7.2 (`sorgenti/patch_272/`, `Tesori_v2.7.2_correzioni_design_v1.md` nel progetto), rilegge i nomi delle tabelle dei gradi (2.670 righe) e corregge prezzi e CD cambiati. Le `CORREZIONI` dei talenti di `aggiorna_db_v12.py` sono ora nel manuale: restano nel passo v1.2, che legge ancora il 2.7.1.
2. Liste degli incantesimi: `python3 sorgenti/parse_incantesimi.py` legge le «Lista degli incantesimi da …» del Capitolo 2 di `sorgenti/docx/Vol. 4 - Libro degli incantesimi 2.4.5.docx` (colonne mappate con gridSpan) → `sorgenti/incantesimi.json`. Per un Vol. 4 nuovo basta sostituire il docx e cambiare il nome nello script.
3. Test del motore: `node sorgenti/test_motore.js` (devono passare tutti).
4. Pagina: `python3 sorgenti/build.py [versione_web.html]` → `www/index.html` (font locali, offline); il parametro facoltativo scrive anche la versione con i font di Google (quella pubblicata come artifact).

## File
- `sorgenti/motore.js`: tutti gli algoritmi di tiro (funzioni pure, dado sostituibile).
- `sorgenti/template.html`: interfaccia (5 schede).
- `Tesori_app_design_v2.md`: decisioni A–I, fa fede.

## Versioni native
- Android: Capacitor (`android/`, `capacitor.config.json`, `package.json`); workflow `.github/workflows/apk.yml` → Release `v1.0.N` con `Tesori-N.apk`.
- Windows: Electron (`desktop/`); workflow `windows.yml` → Release `win-1.0.N` (portatile e installazione).
- Icone e splash: `python3 sorgenti/icone.py`. Prima di ogni `node`: `export NODE_PATH=$(npm root -g)`.
- Il PDF su Android usa Filesystem (cache) + Share; nel browser scarica il file.

## Licenza
Si può scaricare, usare e modificare gratuitamente; il programma e i testi originali non si possono vendere. Le regole di gioco sono distribuite con la Open Game License 1.0a. Dettagli in [LICENZE.md](LICENZE.md), testo completo in [OGL.md](OGL.md).
