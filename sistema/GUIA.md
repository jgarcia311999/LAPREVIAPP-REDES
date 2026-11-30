# Guía de contenido · Carruseles LaPreviapp

Estas reglas mandan sobre cualquier carrusel nuevo (a mano o en la generación semanal).

## Público
- Quien lo ve está **solo en casa, o como mucho con su pareja o un amigo**.
- Cada carta/reto tiene que poder leerse y "jugarse" en ese momento, sin grupo.
- **Prohibido**: "tú y otro jugador…", "elige a dos personas…", "el grupo vota…", "el de tu derecha…", "todos…".
- **Sí**: preguntas para uno mismo ("Cuenta…", "Enseña…", "Abre tu…"), retos individuales, o
  "¿Quién de tus amigos…? Etiquétalo" / "Tú contra quien te ha enviado esto" (empujan a comentar y compartir).
- Al adaptar cartas reales de la app, reescribirlas a esta forma manteniendo la gracia.

## Seguridad de cuenta (TikTok / Instagram)
- Nunca mostrar alcohol, chupitos, gente borracha ni pedir beber en exceso. Nada de drogas (p. ej. descartar la carta "Un porro").
- Preferir "castigo", "reto" a "bebe". Nada sexual explícito; "picante" = cotilleo/vergüenza, no sexo.
- Sin emojis en las imágenes (la identidad son las mascotas). Emojis sí en la descripción.
- Todas las imágenes llevan "+18 · Juega con responsabilidad" (lo pone el generador).

## Formatos por juego
| Juego | Mascota | Diapositivas |
|---|---|---|
| SocialDeck | LIMON | portada + 4 cartas (PREGUNTA, VOTA A, CASTIGO, QUIÉN ES MÁS PROBABLE…) + cierre |
| El Último Acierto | HIELO | portada + fase 1 (¿roja o negra?) + fase 2 (¿mayor o menor?) + fase 3 (¿dentro o fuera?) + fase 4 (¿qué palo?) + resultado + cierre. Cartas al azar cada semana; palos rojos: chapa, pajita; negros: botella, copa |
| ActionWheel | CHAPA | portada + **4 ruletas, una de cada, sin repetir: RETOS, GUERRA, PICANTE, BEBER** + cierre. Números 0–36 distintos en cada tirada |
| MiniGames | CARTASGRIS | portada "Minijuego de la semana" + reglas en 3–4 pasos + cierre "+30 minijuegos" (31 en total) |

- Evitar en MiniGames: Beer pong y El juego del rey.
- En la carta de BEBER: nada de cantidades ni "bebe X"; algo tipo "Brinda por…".
- No repetir cartas, retos ni minijuegos ya publicados (mirar `posts/` y la hoja de planificación).

## Calendario semanal
Lun SocialDeck 20:00 · Mar MiniGames 19:30 · Mié ActionWheel 20:00 · Jue El Último Acierto 19:00 ·
Vie SocialDeck 18:30 · Sáb ActionWheel 13:00 · Dom Reciclaje (repetir el de más guardados con otro gancho).
Hoja: https://claude.ai/artifact/DVKpiWMrCKh7pCNSj5pvXm

## Cómo se genera
Desde `sistema/`: `python3 generar.py posts/<id>.json` → `out/<id>/01.png…` + `descripcion.txt`.
Plantillas: portada, carta, ruleta, acierto, reglas, cta. Ver los JSON de `sistema/posts/` como ejemplo.

## Dónde se guarda
Repositorio GitHub `jgarcia311999/lapreviapp-redes` (siempre) y copia en iCloud Drive › LAPREVIAPP REDES (cuando el Mac está encendido).
Estructura (igual en ambos sitios):
```
semanas/AAAA-MM-DD - Semana del Lunes DD-MM/N Dia DD-MM - Juego - Hora/Dia DD-MM - 01.png … descripcion.txt id.txt
```
En iCloud las carpetas de semana van directamente en la raíz de LAPREVIAPP REDES.
La carpeta de semana empieza por la fecha del lunes en formato AAAA-MM-DD (p. ej. «2026-12-07 - Semana del Lunes 07-12») para que se ordenen bien en GitHub, iCloud y Finder, también al cambiar de año.
N = 1 lunes … 6 sábado. Cada imagen se llama con el día y su posición en el carrusel: «Lunes 30-11 - 01.png», «Miercoles 02-12 - 01.png»… El domingo es Reciclaje: no lleva carpeta.
Nombres de carpetas y archivos SOLO con caracteres ASCII: sin tildes ni «·» ni «ñ» (Miercoles, Sabado, El Ultimo Acierto), porque la app móvil de GitHub no abre rutas con caracteres especiales. Separador « - ». La fecha usa «-» porque «/» no se permite en nombres de carpeta.
