# Pendientes

Cosas deseables que quedaron fuera de la v0.

## Contenido

- [ ] **Formularios.** El sitio de WordPress tenía un formulario de contacto de Jetpack (`/contacto/`) que no se migró. Reemplazarlo por un Google Form o un servicio como Formspree. `/socios/` y `/sumate/` ahora son `/asociate/`, que usa un Google Form.
- [ ] **Fotos en Google Photos.** Las galerías se reemplazaron por un link a un álbum. Falta crear los álbumes y poner el link en el front matter (`fotos: "https://photos.app.goo.gl/..."`) de:
  - `src/tap/fotos-2025.md`
  - `src/regional-latinoamericana.md`
- [ ] **Analytics.** Opcional. Cloudflare Web Analytics es gratis y no usa cookies: se agrega un `<script>` en `src/_includes/base.njk`.

## Dominio (después de la v0)

- [ ] Crear en Cloudflare las zonas de `aapc.org.ar` e `icpc.com.ar` copiando los registros de mail de WordPress.com: MX `smtp.google.com`, los TXT `google-site-verification`, SPF y DMARC.
- [ ] SPF: hoy es `v=spf1 include:_spf.wpcloud.com ~all`. Cambiarlo a `include:_spf.google.com` (WordPress ya no va a mandar mail) y activar DKIM en Google Workspace.
- [ ] `aapc.org.ar`: registros A de GitHub Pages (`185.199.108-111.153`) y CNAME `www` a `marianocrosetti.github.io`, sin proxy (nube gris).
- [ ] `icpc.com.ar`: redirect 301 a `aapc.org.ar` con una regla de Cloudflare.
- [ ] Delegar los dos dominios en NIC.ar a los nameservers de Cloudflare y probar que el mail sigue llegando.
- [ ] Poner `aapc.org.ar` como dominio en GitHub Pages, esperar el certificado y activar "Enforce HTTPS".
- [ ] Dar de baja el plan de WordPress.com uno o dos meses después.
