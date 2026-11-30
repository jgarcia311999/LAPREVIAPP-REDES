# LaPreviapp · Carruseles para TikTok e Instagram

- `semanas/` — carruseles listos para subir, una carpeta por semana ("Semana del Lunes DD-MM") y una por día.
- `sistema/` — generador (`generar.py`), reglas de contenido (`GUIA.md`), mascotas (`assets/`) y el JSON de cada carrusel (`posts/`).

Cada domingo una tarea programada de Claude genera la semana siguiente aquí, y otra la copia a iCloud Drive › LAPREVIAPP REDES cuando el Mac está encendido.

## Web de descargas (móvil)

`web/` + `middleware.js` + `vercel.json` montan una web privada en Vercel para descargar cada carrusel desde el móvil:

- Lista por semanas con el carrusel de hoy/siguiente destacado.
- Botón **Guardar N fotos** que abre el menú de compartir del móvil (en iPhone: "Guardar N imágenes" → Fotos).
- Formato **TikTok** (1080x1920 original) o **Instagram** (1080x1350, 4:5, la diapositiva entera sin recortes; se genera en el propio móvil).
- Copiar el texto de la publicación y marcar si ya se subió a TikTok / Instagram.
- Protegida con contraseña (variable `SITE_PASSWORD` en Vercel). El móvil la recuerda un año; `/logout` cierra sesión.

Vercel reconstruye la web sola en cada push, así que las semanas nuevas aparecen sin hacer nada.
