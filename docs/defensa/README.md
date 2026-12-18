# Material de defensa (videos)

Las observaciones del revisor piden grabaciones de funcionamiento **para la defensa**, no para el cuerpo IEEE del paper. No se incrustan en `docs/paper/main.tex`.

## Escenas a grabar

Alinear con el apéndice de interfaz del paper:

1. **Login / registro JWT** — acceso docente y emisión de token.
2. **Ingesta** — carga de una guía PDF e indexación (chunks visibles o confirmación de ingest).
3. **Tutor anclado** — pregunta cubierta por la guía; respuesta con fuentes citadas.
4. **Fuera de contexto** — pregunta ajena (p. ej. Renacimiento / teoría del color) y rechazo explícito.
5. **SQL Agent** — consulta de solo lectura (media del paralelo B / MAT101 ≈ 7.0).

## Convención de archivos

Guardar aquí, en MP4 o WebM, con nombres estables:

| Archivo | Escena |
|---|---|
| `01_login.mp4` | Acceso JWT |
| `02_ingest.mp4` | Carga e indexación |
| `03_tutor.mp4` | Tutor anclado |
| `04_fuera_contexto.mp4` | Guardrail de cobertura |
| `05_sql.mp4` | SQL de solo lectura |

Duración sugerida: 30–90 s por escena, con la UI a resolución legible y sin datos personales reales.
