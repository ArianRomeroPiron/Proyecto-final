# Pasos para la entrega (checklist)

## 1. Completar tus datos en el documento
1. Abre `docs/generar_documento.py` y cambia `NOMBRE` y `MATRICULA` (líneas 28-29).
2. Ejecuta:
   ```powershell
   python docs/generar_documento.py
   ```
3. Revisa `docs/Proyecto_Final_BiblioGestor.pdf` (21 páginas, Calibri 11, títulos Calibri Light 16, justificado, numerado, sin enlaces).

## 2. GitHub (lo haces tú)
- Haz commit y push de todo el proyecto.
- El repositorio debe ser **público** (Settings → General → Danger Zone → Change visibility). Repos privados o vacíos = 0.
- Después del push, revisa la pestaña **Actions**: la ejecución "Pruebas automatizadas" debe salir en verde.
- No modifiques nada después de entregar (regla 7).

## 3. Jira (ya hecho)
- Espacio **BiblioGestor** (clave BIB): 3 épicas, 11 historias con puntos y criterios, Sprint 1 y Sprint 2 con fechas.
- Los dos correos del profesor ya son usuarios del sitio y pueden ver el espacio.
- Backlog: https://fiao-scrum-grupo.atlassian.net/jira/software/projects/BIB/boards/35/backlog

## 4. Video
- Sigue `docs/GUION_VIDEO.md` (para preparar todo: `.\preparar_video.ps1`).
- Súbelo a tu **OneDrive institucional de ITLA** y compártelo como "Cualquier persona con el enlace puede ver" (o con los correos del profesor).

## 5. Plataforma (ITLA Virtual)
- Sube el PDF (desde OneDrive institucional si así lo pide la tarea).
- En **"Texto en línea"** pega los enlaces (NO dentro del PDF):
  ```
  Repositorio del código: https://github.com/ArianRomeroPiron/Proyecto-final
  Jira (historias de usuario): https://fiao-scrum-grupo.atlassian.net/jira/software/projects/BIB/boards/35/backlog
  Código de pruebas automatizadas: https://github.com/ArianRomeroPiron/Proyecto-final/tree/main/tests
  Ejecuciones de CI: https://github.com/ArianRomeroPiron/Proyecto-final/actions
  Video demostrativo: <enlace de OneDrive>
  ```
- Presiona **"Entregar"**.
