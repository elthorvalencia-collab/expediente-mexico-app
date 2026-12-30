# Expediente México v2.0 PRO

© 2026 Héctor Valencia. Proyecto independiente, sin mezclar con ningún otro.

Toda la historia de México con fuentes públicas y legales: pueblos
originarios a hoy, presidentes uno por uno, guerras contadas desde los
dos lados, corrupción documentada separando sentencia / acusación /
versión oficial / debate, violencia con datos oficiales, ventas y
privatizaciones, deuda, petróleo, estado por estado (32 estados),
documentos clave, mitos con veredicto, lo bueno también, buscador con
voz, asistente local, quiz, juego «Adivina el presidente», modo abuelos
y modo escuela. 57 fotos reales con licencia y crédito
(`CREDITOS-FOTOS.md`). Intro oficial Héctor Valencia v22.4.

## Enlaces
- App: https://elthorvalencia-collab.github.io/expediente-mexico-app/
- Descarga (Android / iPhone / QR / cartel): https://elthorvalencia-collab.github.io/expediente-mexico-app/descarga.html
- iPhone: https://elthorvalencia-collab.github.io/expediente-mexico-app/app/
- APK Android v2.0 PRO: https://github.com/elthorvalencia-collab/expediente-mexico-app/releases/download/v2.0/expediente-mexico.apk

## Cuentas y dueño
- Invitado y cuenta local nombre+PIN funcionan (guardada solo en el
  celular). Compartir por WhatsApp funciona. Google y Facebook están
  **en preparación** (registro propio de la app; Facebook/Meta sin
  publicar hasta verificación de negocio): no fingen ningún login.
- Panel privado del dueño 👑 solo con su PIN (registro de administrador
  cerrado al crearlo; el usuario normal nunca ve estadísticas): pase
  libre a todo, precios, cartel QR precargado a la descarga y
  estadísticas reales — descargas del APK desde GitHub y
  usuarios/conectados/visitas del servidor compartido (tablas
  `expediente_*`, ver `servidor/schema-expediente.sql`; hasta correr el
  SQL el panel dice «estadísticas del servidor en preparación»).
- Todo gratis en prueba. Nadie paga sin aviso claro antes.

## Android
- Paquete `com.hectorvalencia.mexicosinmascara`, versionCode 7,
  versionName 1.6, etiqueta «Expediente México», minSdk 24, targetSdk 35.
- Firmado localmente con la llave fija del proyecto (vive fuera del
  repo, jamás se sube): instala encima de versiones anteriores sin
  perder PIN ni datos.
- El APK trae la app completa adentro (un solo archivo, fotos
  incluidas) y funciona sin internet; los enlaces a fuentes y el
  latido de estadísticas necesitan conexión.

## Este repo
La subida es solo texto UTF-8: iconos, QR, cartel y fotos viajan en
base64 (`assets.b64.json`, `img-*.b64`) y el APK firmado en
`apk-*.b64`; `scripts/decode-assets.py` reconstruye los binarios en
GitHub Actions verificando SHA-256 antes de publicar Pages y el
release. La versión web es ligera: `index.html` + `img/` + intro
externo `hv-intro.js`; `app/` es la copia para iPhone.

## v2.0 PRO — Más realista y profesional (2026-12-29)
Orden de Héctor: todo más realista (gráficos y audio), imágenes públicas que se puedan usar, más completo y profesional. 57 fotos reales con licencia y crédito (17 nuevas Pexels: Uxmal, Monte Albán, Taxco, Pátzcuaro, Piedra del Sol, Cañón del Sumidero, Los Cabos, Bacalar, Campeche, Acapulco, Mazatlán, Calakmul, Cholula, San Cristóbal, Pachuca, La Paz e Isla Mujeres), galería en grande con visor a pantalla completa, portada cinematográfica, banners con título, audio suave sin tronidos (clicks, aciertos de quiz/juego, ambiente de viento/mar opcional), voz en español ajustable (velocidad/tono guardados), botón probar sonido, modo abuelos ampliado. Mismo enlace, mismo paquete/llave (versionCode 9), servidor expediente_* y panel 👑 intactos. Gratis en prueba. © 2026 Héctor Valencia.
