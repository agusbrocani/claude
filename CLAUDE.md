# Reglas de este repositorio

Biblioteca de skills de Agustín Brocani. Todo en español.

## Estructura

- `plugins/<grupo>/skills/<skill>/`: las skills. Un grupo es un tema y se instala como un plugin.
- `docs/<grupo>/<skill>.md`: su documentación, para personas. Va fuera de la skill para que Claude no la cargue al usarla.
- `.claude-plugin/marketplace.json`: la lista de grupos.

## Al crear o modificar una skill

1. Seguir `docs/crear-una-skill.md`.
2. En el mismo cambio, actualizar su documento en `docs/`, y el catálogo de `README.md` si cambió el nombre o para qué sirve.
3. Agregar una línea en `CHANGELOG.md`: qué cambió y por qué.
4. Si es de `diagramas-uml`, usar la skill `consistencia-de-diagramas` para revisar las demás del grupo.
5. Correr `python herramientas/validar.py` hasta que dé `OK`.
6. Nombrar el commit según `docs/commits.md`: `tipo(alcance): descripción`, en español.

## Criterios

- Cada skill responde sólo por lo suyo y no nombra a otra. La excepción es una que coordine a su grupo.
- No duplicar skills ni reglas. Si se renombra una, se renombra: no queda la versión vieja.
- `plugin.json` no lleva `version`: así quien lo instaló recibe cada commit.
- No subir datos personales, credenciales ni material de terceros, como enunciados de parciales o libros.
