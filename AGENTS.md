# Instrucciones del proyecto: videos por cuenta

Antes de producir un video solicitado para «Cuenta 1» … «Cuenta 7», leer **CUENTAS.md** (versión cuentas-v2), independientemente de que se entre por Skill Universal, `skill/` o Nijima.

- No usar el personaje original como fallback. **Cuenta 3 = melena oscura, campera violeta, remera clara**, no el castaño con remera negra.
- Resolver el perfil, abrir su JPG, guardar `personaje.json` y comprobar un frame real antes del render largo. El renderer debe consumir el perfil: escribir el número de cuenta en el guion no lo aplica visualmente.
- Si faltan recursos o la cuenta es ambigua, detenerse y aclarar. No simular que quedó aplicado.
- Conservar cabello, ropa, colores y accesorios de esa cuenta durante todas las escenas; animar gestos y acciones según el tema.
- Comprobar la identidad visual también en frames del MP4 final. Los tests del catálogo no sustituyen esta revisión.
- No generar un video si la frase del usuario es solo un ejemplo dentro de una solicitud de modificar la skill.
- Conservar los videos y recursos anteriores. Las versiones de archivos de skills que se sustituyan deben respaldarse.

El paquete portable completo es `skills-cuentas-v2.zip`. No asumir que una rama de trabajo o una instalación de otro chat ya tiene esta actualización.
