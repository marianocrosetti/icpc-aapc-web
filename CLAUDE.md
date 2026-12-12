# Sitio de la AAPC (Eleventy)

Sitio estático. Todo el contenido está en `src/` como Markdown. Lo editamos con Claude Code y git: cada cambio va en un commit, idealmente en una PR.

## Estructura

```
src/
  index.md                 Home
  tap/2026.md              Torneo Argentino de Programación, edición actual  -> /tap/
  tap/2025.md, 2024.md     Ediciones anteriores                              -> /tap-2025/, /tap-2024/
  tap/resultados-AAAA.md   Resultados de cada año                            -> /resultados-tap-AAAA/
  tc/2026.md               Training Camp Argentina, edición actual           -> /tc/
  tc/2025.md, 2024.md      Ediciones anteriores                              -> /tc-2025/, /tc-2024/
  asociate.md              Cómo asociarse y pagar la cuota                   -> /asociate/
  links-utiles.md          Comunidad, competencias y material para aprender  -> /links-utiles/
  *.md                     Otras páginas sueltas (regional, contacto…)
  uploads/                 Imágenes y PDFs, por año y mes (como en WordPress)
  assets/style.css         Todo el estilo del sitio
  _includes/base.njk       Layout: header, menú, encabezado de página, footer
  _includes/home.njk       Layout de la home
  _data/site.json          Nombre, email, menú y redes sociales
  _data/redirects.json     URLs viejas que redirigen a las nuevas
```

La URL de cada página la define `permalink:` en su front matter, no el nombre del archivo.

## Tareas comunes

### Nueva edición del TAP o del TC (por ejemplo 2027)

Las ediciones viejas no se actualizan: cada año es una copia que se edita.

1. En `src/tap/2026.md` cambiá `permalink: "/tap/"` por `permalink: "/tap-2026/"`.
2. Copiá `src/tap/2026.md` a `src/tap/2027.md`. Ahí poné `permalink: "/tap/"`, `anio: 2027`, el título nuevo y actualizá el contenido.
3. Agregá la edición 2026 a `src/tap/ediciones-anteriores.md` si corresponde.
4. Revisá los links que apuntaban a `/tap/` esperando la edición vieja.

Lo mismo para el TC (`src/tc/`). Las fotos van en un álbum de Google Photos: `fotos: "https://photos.app.goo.gl/..."` en el front matter y `{% include "fotos.njk" %}` donde se quiera el botón.

### Imágenes y PDFs

Ponelos en `src/uploads/AAAA/MM/` y enlazalos con una ruta absoluta: `![](/uploads/2027/03/afiche.png)`. Achicá las fotos a 1600px de ancho como máximo antes de commitearlas (`sips -Z 1600 foto.jpg` en macOS).

### Menú y footer

Se editan en `src/_data/site.json`. El menú es plano, sin submenús. El ítem con `"destacado": true` se muestra como botón a la derecha (hoy, "Asociate") y en el celular queda visible al lado del ☰.

## Campos del front matter

Cada página arranca con un encabezado que arma el template (`src/_includes/base.njk`) a partir del front matter. Así todas las páginas se ven igual y no hace falta HTML para eso:

```yaml
title: "Torneo Argentino de Programación 2026"   # título grande del encabezado
serie: "tap"            # opcional: "tap" o "tc". Muestra arriba del título el nombre de la serie, con link a la edición actual
bajada: "…"             # opcional: una frase debajo del título
acciones:               # opcional: botones del encabezado. El primero es el principal, el resto secundarios
  - { texto: "Resultados", url: "/resultados-tap-2026/" }
  - { texto: "Juez online", url: "https://codeforces.com/gym/106682" }
auspicia:               # opcional: sponsor de la página, aparece a la derecha del encabezado
  texto: "Auspicia"
  nombre: "Huawei"
  logo: "/uploads/2026/09/image-1.png"
ocultarTitulo: true     # opcional: sin encabezado (páginas que arrancan con una portada propia, como /tc/)
```

La **home** (`src/index.md`) usa `layout: home.njk`. Casi todo se edita en su front matter:

- `hero`: título, bajada, foto y dos botones.
- `camino`: las etapas, de la primera a la Final Mundial (TAP, Training Camp, Regional, Copa Programadores de América, Final Mundial). Cada una es una tarjeta numerada con foto y la fecha del año (`fecha`), que hace de calendario: actualizala cada temporada.
- `equipo`: grupos de personas (comisión directiva y resto del equipo), todos con el mismo formato: nombre, foto y cargo opcional.

El contenido Markdown es el texto "¿Qué es la programación competitiva?" y la sección de la asociación (historia, objetivos, estatuto). Las viejas páginas `/icpc/` e `/institucional/` redirigen a estas secciones.

## Convenciones

- Nada de estilos por página: todo sale de `src/assets/style.css`. Si algo nuevo hace falta en varias páginas, se agrega como clase o como campo del template, no como `style=""`.
- Botones: preferí `acciones` en el front matter. En el contenido, una fila de botones lleva un solo botón principal (el primero); los demás se ven como secundarios automáticamente.

- Contenido en Markdown. Para bloques con diseño se puede usar HTML con estas clases de `style.css`:
  - `<div class="buttons center">` con `<a class="btn" href="…">` adentro: fila de botones.
  - `<div class="cols">` con un `<div>` por columna: columnas que se apilan en el celular.
  - `<section class="cover">` con un `<img class="cover-bg">` adentro: portada con foto de fondo.
  - `<div class="gallery">`: grilla chica de imágenes (logos de sponsors).
  - `class="center"`: centrar.
- Dentro de un bloque HTML no dejes líneas en blanco: en Markdown, una línea en blanco cierra el bloque.
- Los links internos van con ruta absoluta (`/tap/`), sin dominio. El build les agrega el prefijo cuando el sitio vive en una subcarpeta.
- Si cambiás la URL de una página, agregá la vieja a `src/_data/redirects.json`.

## Verificar antes de commitear

```sh
npm run build   # tiene que terminar sin errores
npm start       # mirar las páginas tocadas en http://localhost:8080
```
