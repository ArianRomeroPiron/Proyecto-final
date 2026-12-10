# Guion del video — BiblioGestor (12 a 15 minutos)

Sigue el orden del video de referencia: presentación → Jira → demostración → pruebas → GitHub → cierre.
Lo que está en > es lo que dices. Dilo con tus palabras, no lo leas palabra por palabra.

## Antes de grabar

1. Primero sube el proyecto a GitHub y espera que **Actions** salga en verde. Jira ya está listo (espacio BiblioGestor).
2. En PowerShell, dentro de la carpeta del proyecto :
   ```powershell
   .\preparar_video.ps1
   ```
   Si PowerShell no deja ejecutar el script: `powershell -ExecutionPolicy Bypass -File .\preparar_video.ps1`
3. Abre la carpeta del proyecto en VS Code con una terminal nueva (para las pruebas).
4. Quita el autocompletado del navegador (o usa una ventana de incógnito), cierra notificaciones y agranda la letra (Ctrl + +).
5. OBS: capturar pantalla completa y el micrófono. Haz una prueba de 20 segundos y escúchala.

---

## 1. Presentación (1 min) — pantalla: login de BiblioGestor

> "Hola, buenas. Soy Arian Ernesto Romero Piron, matrícula 2025-0896. Este es mi proyecto final de Programación III: BiblioGestor, un sistema para controlar los préstamos de una biblioteca escolar.
> En muchas bibliotecas todavía se anota en un cuaderno quién se llevó cada libro. Entonces nadie sabe qué libros quedan disponibles, a quién hay que reclamarle, y hay libros que nunca vuelven.
> Con esta aplicación se registra cada libro, se anota cada préstamo con su fecha de devolución, y el sistema marca los que están vencidos. Antes de entrar quiero enseñarles cómo organicé el trabajo."

## 2. Jira (2 min) — pestaña del Backlog

> "Trabajé con Scrum en Jira. Hay tres épicas: usuarios y seguridad, catálogo, y préstamos y devoluciones. Son once historias de usuario que suman 39 puntos, en dos sprints: el primero tiene 18 y el segundo 21."
> "Cada historia tiene el formato 'como… quiero… para…'."

- Abre y lee la descripción de **HU-03 Registrar libro**, **HU-06 Buscar libros** y **HU-08 Registrar préstamo**.
- En HU-08 señala un criterio: > "Vale 8 puntos, y uno de sus criterios es que el plazo debe ser de 1 a 30 días; fuera de eso se rechaza. Ahorita lo van a ver."
- Baja y muestra el Sprint 2 en el backlog.

## 3. Demostración (6 a 7 min) — pestaña de la aplicación

**Entrar (HU-01, HU-02)**
- Clic en "Regístrese". Usuario `bibliotecaria`, clave `123` → error. Después `biblio123`.
> "No acepta contraseñas de menos de 6 caracteres, y la contraseña se guarda cifrada."
- En el login escribe una clave mala → "Usuario o contraseña incorrectos". Luego la correcta.

**Catálogo (HU-09)**
> "Este es el catálogo. Arriba hay un aviso: de El principito queda uno solo y de los cuentos de Juan Bosch no queda ninguno."

**Llegó un libro nuevo (HU-03, HU-04)**
- "+ Nuevo libro": código `L01`, "Don Quijote de la Mancha", "Miguel de Cervantes", "Clásico", ejemplares `-2` → Guardar.
> "No me deja: los ejemplares no pueden ser negativos."
- Corrige a `2` → Guardar. > "Tampoco: ese código ya lo tiene otro libro."
- Cambia el código a `L07` → Guardar.
- "Editar" → ejemplares `3`. > "Llegó una copia más de la que conté."

**Buscar (HU-06)**
- `vargas` → Buscar. Luego `novela`. Después vacía el buscador.
> "Si un estudiante pregunta por un libro, lo busco por título, autor, código o categoría sin revisar estante por estante."

**Reponer (HU-07)**
- En El principito escribe `4` → "Agregar". > "Pasó de 1 a 5 y salió del aviso."

**Prestar (HU-08)**
- "Nuevo préstamo": Cien años de soledad, lector `Ana Pérez`, `7` días.
> "Ana se lleva este libro por una semana. El sistema calcula la fecha de devolución y descuenta un ejemplar."
- Otro: El principito, lector `Pedro Gómez`, `45` días → rechazado. Cambia a `15`.
- Abre la lista de libros del formulario: > "El de Juan Bosch no aparece porque no hay ninguno disponible."

**Cobrar los libros (HU-10)**
- "Préstamos activos".
> "Aquí están todos. El de Carlos Díaz está vencido, en rojo: ese es al que hay que llamar."
- "Devolver" en el de Carlos → vuelve al Catálogo: los cuentos de Juan Bosch ahora tienen 1 ejemplar.

**Cierre de la demo (HU-11, HU-05, HU-02)**
- "Exportar CSV" y abre el archivo. > "Con esto se hace el inventario en Excel."
- Eliminar Don Quijote → se elimina. Eliminar Cien años de soledad → "tiene préstamos registrados".
> "No deja borrar un libro con préstamos para no perder el historial."
- "Cerrar sesión".

## 4. Pruebas automatizadas (3 min) — VS Code

> "El proyecto tiene 35 pruebas automatizadas: 9 unitarias para las reglas del negocio, 25 de integración por historia de usuario y 1 de interfaz con Playwright que recorre todo el sistema."

```powershell
python -m pytest
```

> "Todas pasan. Ahora la de interfaz con el navegador visible. Yo no voy a tocar nada."

```powershell
python -m pytest tests/test_e2e.py --headed --slowmo 500
```

> (mientras corre) "Abre un navegador real y hace lo que haría un usuario: se registra, inicia sesión, registra libros, presta y devuelve. En cada paso guarda una captura como evidencia."

- Abre la carpeta `docs/evidencias/e2e` y muestra 2 o 3 capturas; enseña la hora del archivo. > "Estas las acaba de tomar la prueba."
- Genera y abre el reporte:

```powershell
python -m pytest --html=reporte-pruebas.html --self-contained-html
Start-Process reporte-pruebas.html
```

> "35 aprobadas, 0 fallidas."

## 5. GitHub (1 min) — pestañas del repositorio y Actions

> "Todo el código está en GitHub. Configuré GitHub Actions para que en cada push instale las dependencias y corra todas las pruebas, incluida la de interfaz. Si alguna falla, sale en rojo."

Si el repositorio tiene un solo commit, dilo: > "Lo desarrollé en mi computadora y lo subí completo al terminar."

## 6. Cierre (30 s)

> "En resumen, este primer release cubre el ciclo completo de un préstamo: registrar los libros, prestarlos con fecha, ver los vencidos y recibir las devoluciones. Se planificó con Scrum en Jira y se verifica con pruebas automatizadas. Muchas gracias."
