# L’Arte di Rallentare nell’Era dell’Iper-Velocità

Sito ufficiale del libro di Nicola Mastromarino: https://www.artedirallentare.it/

Sito statico bilingue, senza framework o build step, configurato per Vercel.

## Struttura

- `index.html`, `en/index.html`: presentazione delle edizioni italiana e inglese.
- `evento.html`: archivio dell'incontro del 5 dicembre 2026.
- `test.html`, `en/test.html`: esercizio interattivo di attenzione, non diagnostico.
- `style.css`: foglio di stile condiviso.
- `robots.txt`, `sitemap.xml`, `llms.txt`: indicizzazione e descrizione del sito.
- `vercel.json`: URL puliti e header HTTP.

## Sviluppo locale

Usare `npx vercel dev` per riprodurre le route senza estensione. In alternativa, `python -m http.server 8000` serve i file statici, ma non replica le rewrite Vercel.

Le copertine e le fotografie originali sono conservate. La locandina ad alta risoluzione è un download intenzionale, non una risorsa da caricare nella home.

Prima del rilascio verificare navigazione mobile, entrambe le lingue, acquisto Amazon, esercizio interattivo, pagina evento e metadati.
