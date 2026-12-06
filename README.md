# icpc-aapc-web

Sitio de la **Asociación Argentina de Programación Competitiva** ([aapc.org.ar](https://aapc.org.ar), también [icpc.com.ar](https://icpc.com.ar)).

Hecho con [Eleventy](https://www.11ty.dev/) y publicado en GitHub Pages. Antes estaba en WordPress.com.

- Vista previa: https://marianocrosetti.github.io/icpc-aapc-web/
- Pendientes: [TODO.md](TODO.md)
- Cómo editar (para personas y para Claude): [CLAUDE.md](CLAUDE.md)

## Correrlo localmente

```sh
npm install
npm start          # http://localhost:8080, se recarga al guardar
npm run build      # genera _site/
```

## Deploy

Cada push a `main` compila y publica con GitHub Actions (`.github/workflows/deploy.yml`).

## Migración desde WordPress

`scripts/wp2md.py` convirtió una sola vez las páginas publicadas (API REST de WordPress) a Markdown y bajó las imágenes y PDFs a `src/uploads/`. Ya no hace falta correrlo: el contenido se edita en `src/`.
