# Skills para Claude

Biblioteca de skills de Agustín Brocani, documentadas y listas para usar en cualquier proyecto.

Una **skill** es una carpeta con instrucciones, y a veces scripts, que Claude lee cuando el pedido coincide con lo que hace. No hay que invocarla: alcanza con pedir la tarea.

## Catálogo

| Grupo | Skill | Para qué sirve |
| --- | --- | --- |
| [diagramas-uml](docs/diagramas-uml/README.md) | [diagrama-de-casos-de-uso](docs/diagramas-uml/diagrama-de-casos-de-uso.md) | Dibujar actores, casos de uso, include y extend |
| | [especificacion-de-casos-de-uso](docs/diagramas-uml/especificacion-de-casos-de-uso.md) | Escribir el detalle de un caso de uso |
| | [diagrama-de-clases](docs/diagramas-uml/diagrama-de-clases.md) | Dibujar el diagrama de clases de diseño |
| | [consistencia-de-diagramas](docs/diagramas-uml/consistencia-de-diagramas.md) | Mantener los tres anteriores de acuerdo entre sí |

## Instalar

Elegir **una sola** forma: con dos, la misma skill queda duplicada.

### En un proyecto, dentro de `.claude`

```
git clone https://github.com/agusbrocani/claude.git
cd claude
python herramientas/instalar.py ruta/al/proyecto --grupo diagramas-uml
```

Copia las skills a `ruta/al/proyecto/.claude/skills/`. Si esa carpeta se sube al repositorio del proyecto, las tiene todo el equipo.

| Para | Comando |
| --- | --- |
| Elegir skills sueltas | `python herramientas/instalar.py ruta/al/proyecto diagrama-de-clases` |
| Tenerlas en todos tus proyectos | `python herramientas/instalar.py --personal --grupo diagramas-uml` |
| Ver qué hay | `python herramientas/instalar.py --lista` |

Volver a correrlo actualiza las que ya estaban. También se pueden copiar a mano: cada skill va directamente en `.claude/skills/`, sin las carpetas intermedias de este repositorio.

### Como plugin en Claude Code

```
/plugin marketplace add agusbrocani/claude
/plugin install diagramas-uml@agusbrocani
```

Se actualiza con `/plugin marketplace update agusbrocani`, sin copiar nada. Es la forma más cómoda para compartirlas.

### En la app de Claude

En la página Plugins: **Add › Add marketplace**, poner `agusbrocani/claude` y agregar el plugin. Con **Sync automatically** toma los cambios del repositorio.

## Requisitos

Los scripts de dibujo necesitan Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Están probados en Linux; en Windows y Mac buscan el navegador en sus carpetas habituales, pero todavía no se probaron ahí.

## Agregar o cambiar una skill

Ver [Crear una skill](docs/crear-una-skill.md) y [cómo nombrar los commits](docs/commits.md). Los cambios quedan en el [historial](CHANGELOG.md).
