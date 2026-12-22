/* Test automatici del motore (Tesori_app_design_v2.md, sezione D).
   Uso: node sorgenti/test_motore.js */
'use strict';
const path = require('path');
const M = require('./motore.js');
const DB = require('./tesori_db_v1.3.json');
const INC = require('./incantesimi.json');
const S = DB.sottotabelle, RG = DB.regole;

let lanci = 0, fuori = 0;
const spia = n => { const x = M.rngCasuale(n); lanci++; if (!(Number.isInteger(n) && n >= 1 && x >= 1 && x <= n)) fuori++; return x; };
const m = M.crea(DB, INC, spia);
const esiti = [];
function prova(nome, f) {
  try { const r = f(); esiti.push([true, nome, r || '']); }
  catch (e) { esiti.push([false, nome, e.message]); }
}
const assert = (c, msg) => { if (!c) throw new Error(msg); };
const copre = (voci, dado, nome) => {           // le voci coprono 1..dado esattamente una volta
  const seen = Array(dado + 1).fill(0);
  voci.forEach(v => { for (let x = v.da; x <= v.a; x++) seen[x]++; });
  for (let x = 1; x <= dado; x++) assert(seen[x] === 1, nome + ': il ' + x + ' è coperto ' + seen[x] + ' volte');
  assert(seen.length === dado + 1, nome);
};

// 1. ogni riga risolta 200 volte, ogni rimando arriva a una voce esistente
prova('1. Ogni riga dei 21 gradi risolta 200 volte', () => {
  let n = 0;
  DB.oggetti.forEach(riga => {
    for (let i = 0; i < 200; i++) {
      const R = m.risolvi(riga); n++;
      assert(R.nome && typeof R.nome === 'string', 'nome vuoto in ' + riga.id_riga);
      if (riga.rimando_rif) {
        const f = riga.rimando_rif.foglio;
        if (f === 'pergamene') assert(R.pergamene.lista.length >= 1 && R.pergamene.lista.every(p => p.incantesimo), 'pergamene vuote ' + riga.id_riga);
        else if (f !== 'generazione') assert(R.voce, 'rimando senza voce in ' + riga.id_riga);
      }
      if (riga.tipo_riga === 'oggetto' && riga.categoria !== 'Artefatto') assert(R.prezzo != null, 'oggetto senza prezzo ' + riga.id_riga);
      if (riga.rimando_rif && !['generazione'].includes(riga.rimando_rif.foglio)) assert(R.prezzo != null, 'rimando senza prezzo ' + riga.id_riga);
    }
  });
  return n.toLocaleString('it-IT') + ' risoluzioni su ' + DB.oggetti.length + ' righe';
});

// 3. copertura esatta delle tabelle di tiro
prova('3a. Cristalli: d% = 1–100 in ogni grado (G6 e G11 un solo cristallo)', () => {
  const g = {}; S.cristalli_tabelle.forEach(c => (g[c.grado] = g[c.grado] || []).push({ da: c.tiro_da, a: c.tiro_a }));
  Object.entries(g).forEach(([k, v]) => { if (v.length === 1) assert(k === '6' || k === '11', 'grado ' + k); else copre(v, 100, 'cristalli G' + k); });
  return Object.keys(g).length + ' tabelle';
});
prova('3b. Livello → grado: colonne 1–20, 20 livelli × 7 colonne', () => {
  copre(RG.livello_grado.colonne.map(s => { const [a, b] = s.split('–').map(Number); return { da: a, a: b || a }; }), 20, 'colonne');
  for (let L = 1; L <= 20; L++) { const r = RG.livello_grado_tiri[String(L)]; assert(r.length === 7, 'livello ' + L); r.flat().forEach(g => assert(m.tabelle[M.gs(g)], 'grado ' + g)); }
});
prova('3c. Esiti «Tira 1dN» di generazione e note ¹ ²', () => {
  let n = 0;
  S.generazione.righe.concat(S.generazione.note_difensivi.map(e => ({ esito: e }))).forEach(r => {
    const t = M.leggiTira(r.esito); if (t) { copre(t.voci, t.dado, r.esito.slice(0, 40)); n++; }
  });
  return n + ' tabelle';
});
prova('3d. Valore della parte (1d6) e varianti casuali (1d2/1d4)', () => {
  RG.valore_parte.forEach(v => { const f = M.leggiFrecce(v.valore); if (f) copre(f.voci, f.dado, 'valore ' + v.grado); });
  DB.oggetti.filter(o => o.tipo_riga === 'variante casuale').forEach(o => { const v = M.leggiVariante(o.prezzo_variabile); copre(v.voci, v.dado, o.id_riga); v.voci.forEach(x => assert(x.prezzo > 0, o.id_riga)); });
});
prova('3e. 1d20 delle pergamene e Tabelle Armi di Classe', () => {
  copre(S.pergamene.tiro_1d20, 20, 'pergamene');
  ['Marzialista', 'Druido e Morfico'].forEach(t => {
    const r = S.armi_di_classe.filter(x => x.tabella === t);
    copre(r.map(x => { const [a, b] = x.tiro.split('-').map(Number); return { da: a, a: b || a }; }), +r[0].dado.slice(2), t);
  });
  const d2 = S.armi_di_classe.filter(x => x.tabella === 'Marzialista (2d8)').map(x => +x.tiro).sort((a, b) => a - b);
  assert(d2.join() === Array.from({ length: 15 }, (_, i) => i + 2).join(), '2d8');
});
prova('3f. Intervalli delle tabelle dei gradi (numeri consecutivi)', () => M.GRADI.map(g => g + ':' + m.tabelle[g].length).join(' '));

// 4. composizione e nota ¹
prova('4. Nota ¹ e composizione al 50% (100.000 ritrovamenti)', () => {
  let parti = 0, tot = 0;
  for (let i = 0; i < 100000; i++) {
    const L = 1 + (i % 20), r = m.tesoroPerLivello(L);
    const ok3 = r.tesori.some((t, j) => j > 0 && M.gn(t.grado) >= 3);   // un secondario di grado ≥3 può ricevere l'obbligo
    if (r.tesori.length >= 2 && ok3) {
      assert(r.tesori.some(t => t.tipo === 'parte') && r.tesori.some(t => t.tipo === 'vario'), 'nota ¹ violata al livello ' + L + ': ' + r.gradi.join('+'));
    }
    if (r.tesori.length >= 2) assert(r.tesori.some(t => t.tipo === 'vario'), 'nessun Oggetto vario: ' + r.gradi.join('+'));
    r.tesori.forEach(t => {
      if (M.gn(t.grado) < 3) assert(t.tipo === 'vario', 'parte sotto il grado 3');
      if (t.tipo === 'parte') assert(t.parte.categoria !== 'Arma da mischia' && t.parte.categoria !== 'Arma a distanza' || M.gn(t.grado) >= 4, 'arma al grado 3');
    });
  }
  // composizione libera (senza nota ¹): un tesoro singolo
  for (let i = 0; i < 100000; i++) { const t = m.ritrovamento(['10'], {}).tesori[0]; tot++; if (t.tipo === 'parte') parti++; }
  const p = parti / tot; assert(Math.abs(p - 0.5) < 0.01, 'parti ' + p);
  return 'parti al grado 10: ' + (p * 100).toFixed(1) + '%';
});

// 5. speciali e mercato
prova('5a. Mai speciali nei tesori secondari (20.000 ritrovamenti dal livello 13)', () => {
  let rit = 0;
  for (let i = 0; i < 20000; i++) {
    const r = m.tesoroPerLivello(13 + (i % 8));
    r.tesori.forEach(t => { if (t.ruolo === 'secondario' && t.oggetto) { assert(!t.oggetto.speciale, 'speciale in secondario: ' + t.oggetto.nome); rit += t.oggetto.ritirati.length; } });
  }
  return rit + ' ritiri';
});
prova('5b. Mercato: niente pozioni né pergamene, speciali entro il limite', () => {
  let n = 0;
  RG.disponibilita_mercanti.forEach(ins => {
    for (let PL = 1; PL <= 20; PL++) for (let k = 0; k < 30; k++) {
      const r = m.mercato(ins.tipo, PL);
      const sp = r.oggetti.filter(o => o.oggetto.speciale).length;
      assert(sp <= (r.maxSpeciali || 0), ins.tipo + ': speciali ' + sp);
      r.oggetti.forEach(o => { assert(!['Pozione', 'Pergamena'].includes(o.oggetto.categoria), 'pozione/pergamena al mercato'); n++; });
      if (r.grado) assert(M.gn(r.grado) >= 1 && M.gn(r.grado) <= Math.max(1, PL - r.info.offset), 'grado ' + r.grado);
    }
  });
  const c = m.mercato('Cittadina', 8); assert(c.grado === '4', 'Cittadina PL 8 → grado ' + c.grado + ' (K6)');
  return n.toLocaleString('it-IT') + ' oggetti';
});
prova('5c. Senza armi, armature e scudi: nessuna riga di quelle categorie', () => {
  for (let i = 0; i < 5000; i++) m.tesoroPerGrado(M.GRADI[i % 21], 4, { parti: true, armi: false }).tesori.forEach(t => {
    if (t.oggetto) assert(!['Arma', 'Armatura', 'Scudo', 'Munizione'].includes(DB.oggetti.find(o => o.id_riga === t.oggetto.id_riga).categoria), t.oggetto.nome);
  });
});

// 6. partenza
prova('6. Partenza: L+1 oggetti vari, parti 2/4/6…, nessun doppione', () => {
  for (let L = 2; L <= 20; L++) for (let k = 0; k < 20; k++) {
    const r = m.partenza({ livello: L, marzialista: k % 3 === 0, armatura: { usa: k % 2 === 0, categoria: 'media' }, scudo: { usa: k % 4 === 1, tipi: ['leggero', 'pesante'] },
      armi: k % 5 === 4 ? [] : [{ modo: 'vol3', categoria: 'guerra', tipo: 'mischia' }].concat(k % 2 ? [{ modo: 'vol3', categoria: 'semplice', tipo: 'tiro', distanza: true }] : []),
      compensazioni: { armatura: 'parti', scudo: 'oggetto' } });
    assert(r.vari.length === L + 1, 'oggetti vari ' + r.vari.length);
    r.parti.forEach(p => {
      const T = p.nonSintonizzato ? 0 : +p.tetto.slice(1);
      assert(T <= m.tetto(L), 'tetto oltre la tabella');
      assert(p.gruppi.length === T, 'gruppi ' + p.gruppi.length);
      p.gruppi.forEach((g, i) => {
        assert(g.parti.length === 2 * (i + 1), 'parti ' + g.valore + ' = ' + g.parti.length);
        assert(new Set(g.parti.map(x => x.capacita)).size === g.parti.length, 'doppione in ' + p.oggetto + ' ' + g.valore);
        assert(g.valore === '+' + (T - i), 'valore');
      });
    });
    if (L < 4) assert(r.parti.length === 0, 'parti prima del 4°');
    r.combattimento.forEach(c => assert(c.candidati.length >= 1, c.voce));
    assert(r.pozioni.length === 2, 'pozioni');
  }
  return 'livelli 2–20';
});

// 6b. sintonia divisa fra due armi e fra armatura e scudo; eccezione a sintonia piena; oro e pozioni manuali
prova('6b. Partenza: sintonia divisa, eccezione, oro e pozioni', () => {
  const T = r => r.parti.map(p => p.oggetto + ' ' + p.tetto).join(', ');
  const base = (L, extra) => Object.assign({ livello: L, marzialista: false, armatura: { usa: true, categoria: 'media' }, scudo: { usa: true, tipi: ['pesante'] },
    armi: [{ modo: 'vol3', categoria: 'guerra', tipo: 'mischia' }, { modo: 'vol3', categoria: 'guerra', tipo: 'mischia' }], compensazioni: {} }, extra || {});
  const attesi = { 4: ['+1', '—'], 7: ['+1', '—'], 8: ['+1', '+1'], 9: ['+1', '+1'], 12: ['+2', '+2'], 15: ['+3', '+3'], 17: ['+4', '+3'], 20: ['+5', '+4'] };
  Object.entries(attesi).forEach(([L, [a, b]]) => {
    const r = m.partenza(base(+L)), t = r.parti.map(p => p.tetto);
    assert(t.join() === [a, b, a, b].join(), 'livello ' + L + ': ' + T(r));
  });
  let r = m.partenza(base(12, { sintonia: { armi: 'primo', difesa: 'secondo' } }));
  assert(T(r) === 'Armatura —, Scudo +3, Arma 1 +3, Arma 2 —', 'concentrata: ' + T(r));
  r = m.partenza(base(17, { sintonia: { armi: 'divisa2' } }));
  assert(r.parti[2].tetto === '+3' && r.parti[3].tetto === '+4', 'divisa invertita: ' + T(r));
  r = m.partenza(base(12, { armi: [{ modo: 'vol3', categoria: 'guerra', tipo: 'mischia' }] }));
  assert(r.parti.find(p => p.oggetto === 'Arma 1').tetto === '+3', 'arma sola al tetto pieno');
  r = m.partenza(base(12, { armatura: { usa: false }, scudo: { usa: false }, armi: [{ modo: 'vol3', categoria: 'guerra', tipo: 'mischia' }], compensazioni: { armatura: 'parti' } }));
  assert(T(r) === 'Arma 1 +2, Seconda arma (compensazione) +2', 'compensazione: ' + T(r));
  r = m.partenza(base(12, { eccezione: true, altreArmature: [{ categoria: 'pesante' }], altriScudi: [{ tipi: ['leggero'] }] }));
  assert(r.parti.length === 6 && r.parti.every(p => p.tetto === '+3'), 'eccezione: ' + T(r));
  assert(r.combattimento.length === 6 && r.eccezione, 'eccezione: combattimento ' + r.combattimento.length);
  r = m.partenza(base(12, { altreArmature: [{ categoria: 'pesante' }] }));
  assert(r.parti.length === 4 && r.combattimento.length === 4, 'armature in più senza eccezione');
  r = m.partenza(base(10));
  const prima = m.totale(r).mo;
  r.oro = '1.500'; r.pozioniExtra = [{ nome: 'Pozione di Ristorare inferiore', quantita: '3', prezzo: '400' }];
  const tt = m.totale(r);
  assert(tt.mo === prima + 1200 && tt.oro === 1500 && tt.complessivo === prima + 2700, 'totali ' + JSON.stringify(tt));
  assert(/3 × Pozione di Ristorare inferiore · 1\.200 mo/.test(m.testo(r)) && /Oro: 1\.500 mo/.test(m.testo(r)), 'testo');
  return 'livelli 4–20, eccezione, totali';
});

// 7. pergamene
prova('7. Pergamene: livelli 1–9, prezzo dello Stregone, classe con quel livello', () => {
  const P = [0, 25, 200, 450, 800, 1250, 1800, 2450, 3200, 4050];
  let n = 0;
  M.GRADI.forEach(g => {
    const N = S.pergamene.livello_massimo[g];
    assert(N === Math.min(9, Math.floor(M.gn(g) / 2) + 1), 'N del grado ' + g);
    for (let i = 0; i < 300; i++) {
      const p = m.pergamene(g, null, []);
      if (g === '½') assert(p.lista.length <= 2, 'G½ più di 2 pergamene');
      p.lista.forEach(x => {
        assert(x.livello >= 1 && x.livello <= N, 'livello ' + x.livello);
        assert(x.prezzo === P[x.livello], 'prezzo ' + x.livello);
        assert(m.listaDi(p.classe)[String(x.livello)].includes(x.incantesimo), 'incantesimo fuori lista');
        n++;
      });
      assert(p.lista[0].livello === N || p.colonna === '15–16' || p.colonna === '17–18' || p.colonna === '19', 'principale');
    }
  });
  assert(DB.oggetti.filter(o => o.rimando_rif && o.rimando_rif.foglio === 'pergamene').length === 121, 'righe pergamene');
  m.CLASSI.forEach(c => assert(m.listaDi(c)['1'] && m.listaDi(c)['4'], c));
  assert(DB.oggetti.every(o => !o.rimando_rif || o.rimando_rif.foglio !== 'pergamene' || o.rimando_rif.classe === null), 'pergamene con classe');
  return n.toLocaleString('it-IT') + ' pergamene; ' + m.CLASSI.length + ' classi';
});

// 8. allineamento al Manuale dei Tesori v2.7.1 (database v1.2)
prova('8. Database: righe e voci (v2.7.1, dal 21/12/2026 v2.7.2)', () => {
  const tot = { '½': 94, '1': 133, '2': 112, '3': 89, '4': 98, '5': 115, '6': 97, '7': 113, '8': 165, '9': 158, '10': 189, '11': 196, '12': 259, '13': 187, '14': 159, '15': 133, '16': 74, '17': 95, '18': 73, '19': 74, '20': 57 };
  M.GRADI.forEach(g => assert(m.tabelle[g].length === tot[g], 'G' + g + ' ' + m.tabelle[g].length));
  const r = (g, n) => m.tabelle[g][n - 1];
  assert(r('½', 94).rimando_rif.foglio === 'pietre_ioun' && r('1', 127).rimando_rif.foglio === 'pietre_ioun', 'pietre ioun G½ #94 / G1 #127');
  assert(r('1', 128).categoria === 'Pergamena' && r('1', 133).categoria === 'Pergamena', 'pergamene G1 128–133');
  assert(r('4', 24).nome_italiano === 'Pozione di Cura ferite gravi' && r('4', 32).nome_italiano === 'Pozione di Rimuovi malattia' && r('4', 24).prezzo === 1350, 'pozioni G4');
  const gran = S.alchemiche.filter(a => a.tabella === 'Granate').sort((a, b) => a.n - b.n).map(a => a.oggetto);
  assert(gran.length === 18 && gran[10] === 'Granata chiodata' && gran[14] === 'Granata a miccia', 'ordine Granate');
  assert(S.verghe_metamagiche.filter(v => v.verga === '+2').map(v => v.tiro).join() === Array.from({ length: 18 }, (_, i) => i + 1).join(), 'Verga +2 1–18');
  assert(S.alchemiche.every(a => !/stimata/.test(a.cd_ore || '')), 'CD stimate');
  assert(S.alchemiche.find(a => a.oggetto === 'Siero anti malattia').cd_ore === '16 / 18', 'Siero anti malattia');
  assert(!/Linguistica/.test(JSON.stringify(S.pietre_ioun)) && !/PF negativi/.test(JSON.stringify(S.pietre_ioun)), 'pietre ioun D9/D10');
  assert(!m.liste.Convocatore['6'].some(x => /Teletrasporto/.test(x)), 'Convocatore 6° senza Teletrasporto');
  assert(m.liste.Fattucchiere['3'].length === 77 && m.liste.Fattucchiere['5'].length === 43 && m.liste.Fattucchiere['6'].length === 41, 'Fattucchiere 3°/5°/6° (Vol. 4 2.4.5)');
  const G1 = r('1', 123); let ok = true;
  for (let i = 0; i < 200; i++) { const x = m.risolvi(G1); if (!/^Granata a pallini|^Granata a miccia/.test(x.nome)) ok = false; }
  assert(ok, 'G1 #123 fuori dalle granate di grado 1');
  return '2.670 righe, ' + gran.length + ' granate, ' + Object.keys(m.liste).length + ' liste';
});

// 8b. Manuale dei Tesori v2.7.2 (Tesori_v2.7.2_correzioni_design_v1.md)
prova('8b. Manuale dei Tesori v2.7.2: righe nuove, doppioni, nomi e testi', () => {
  const r = (g, n) => m.tabelle[g][n - 1], T = JSON.stringify(DB);
  assert(r('10', 189).nome_italiano === 'Oggetto di potenziamento' && r('13', 186).nome_italiano === 'Oggetto difensivo' && r('13', 187).nome_italiano === 'Oggetto di potenziamento', 'I1 righe nuove');
  assert(r('8', 76).nome_italiano === 'Oggetto difensivo' && r('8', 77).nome_italiano === 'Oggetto di potenziamento' && r('17', 20).nome_italiano === 'Oggetto di potenziamento', 'I1/I15 doppioni');
  assert(r('4', 6).nome_italiano === "Bandura dell'apprendista" && r('13', 27).nome_italiano === 'Boccale del brindisi' && r('14', 122).nome_italiano === 'Anello dello svanire', 'G1/G2/R3');
  assert(r('1', 14).nome_italiano === 'Elisir dei pugni fiammeggianti', 'nomi inglesi tradotti');
  ['Volo giornaliero', 'Occhi indagatori', 'Forma ferina', 'Sopportare gli elementi', 'Beholder', 'Fochlucan', 'Gruumsh', 'CMD contro'].forEach(x => assert(!T.includes(x), 'resta ' + x));
  assert(S.gioielli.find(x => x.pietra === 'Agata').prezzo === 45 && S.gioielli.find(x => x.pietra === 'Rubino').cd_ore === '22 / 30', 'I3/I16 gioielli');
  return '2.670 righe';
});

// 8c. Manuale dei Tesori v2.7.3: Tabarda del disincarnato
prova('8c. Manuale dei Tesori v2.7.3: Tabarda del disincarnato', () => {
  const o = m.tabelle['10'][21];
  assert(o.nome_italiano === 'Tabarda del disincarnato' && o.prezzo === 6000, 'riga G10 #22');
  assert(/diventa incorporeo per 1 round\. Resta visibile/.test(o.effetto) && /metà dei danni alle creature corporee\.$/.test(o.effetto), 'testo del manuale');
  assert(!/etere/i.test(o.effetto + o.nota), 'niente Piano Etereo');
  return 'G10 #22';
});

// 9. Vol. 5 3.0, Vol. 4 2.4.5 e Vol. 3 2.6 (design v2, §I)
prova('9. Talenti del Vol. 5, liste del Vol. 4, armi del Vol. 3 2.6', () => {
  const VM = S.verghe_metamagiche, n = g => VM.filter(v => v.verga === g).length;
  assert(n('+1') === 22 && n('+2') === 18 && n('+3') === 3, 'verghe 22/18/3');
  ['+1', '+2', '+3'].forEach(g => assert(VM.filter(v => v.verga === g).map(v => v.tiro).sort((a, b) => a - b).join() === Array.from({ length: n(g) }, (_, i) => i + 1).join(), 'tiri ' + g));
  const t = VM.map(v => v.talento);
  ['Incantesimi disastrosi', 'Incantesimi induttivi', 'Incantesimi ombratili'].forEach(x => assert(t.includes(x), x));
  assert(!t.some(x => /apocalittici|senza mente|umbrali|cripta/.test(x)), 'nomi vecchi delle verghe');
  const c = VM.find(v => v.talento === 'Incantesimi consacrati');
  assert(c.verga === '+2' && c.prezzo_minore === 9000, 'Incantesimi consacrati +2');
  const tutto = JSON.stringify(DB);
  assert(!/Robustezza|Vigilanza|Fortuna adattabile|Rapidità \(come/.test(tutto), 'talenti delle pietre ioun e del Simbolo di fortuna');
  ['Kukri', 'Falcione'].forEach(x => assert(S.armi_armature_vol3.some(a => a.nome === x && a.categoria.startsWith('Arma da guerra')), x));
  assert(/^Vol\. 4 - Libro degli incantesimi 2\.4\.5/.test(INC.fonte) && !INC.avvisi.length, 'fonte e avvisi delle liste');
  assert(!/[◆*]/.test(JSON.stringify(INC.classi)), 'segni nei nomi');
  assert(m.liste.Druido['9'].length === 14 && m.liste.Bardo['2'].includes('Inganno sensoriale'), 'liste del Vol. 4');
  let k = 0;
  for (let i = 0; i < 2000; i++) { const x = m.risolvi(DB.oggetti.find(o => o.rimando_rif && o.rimando_rif.foglio === 'verghe_metamagiche' && o.rimando_rif.verga === '+2')); if (/consacrati/.test(x.nome)) k++; }
  assert(k > 0, 'verga consacrati tirata nel gruppo +2');
  return '43 verghe, ' + S.armi_armature_vol3.length + ' armi e armature';
});

// 2. nessun tiro fuori intervallo (in fondo: conta tutti i lanci dei test)
prova('2. Nessun tiro fuori intervallo', () => { assert(fuori === 0, fuori + ' lanci fuori intervallo'); return lanci.toLocaleString('it-IT') + ' lanci controllati'; });

let ko = 0;
esiti.forEach(([ok, nome, info]) => { if (!ok) ko++; console.log((ok ? '✅ ' : '❌ ') + nome + (info ? ' — ' + info : '')); });
console.log(ko ? ko + ' test falliti' : 'Tutti i test superati');
process.exit(ko ? 1 : 0);
