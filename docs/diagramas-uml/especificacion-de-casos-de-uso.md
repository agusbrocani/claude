# especificacion-de-casos-de-uso

Escribe el detalle de un caso de uso: quién lo inicia, qué hace cada parte paso a paso, qué puede salir distinto y qué queda hecho.

Ver la [plantilla](../../plugins/diagramas-uml/skills/especificacion-de-casos-de-uso/assets/plantilla.md) y un [ejemplo completo](../../plugins/diagramas-uml/skills/especificacion-de-casos-de-uso/references/ejemplo.md).

## Cómo pedirla

- "Especificá el caso de uso Registrar Devolución"
- "Agregá un flujo alternativo por si no hay stock"
- "¿Están bien las precondiciones?"

## Qué necesita y qué entrega

| Necesita | Entrega |
| --- | --- |
| El caso de uso y el enunciado. Si hay diagrama, toma los nombres de ahí | La especificación completa, y en el chat las dudas del enunciado |

Si no sabe quién es el autor, lo pregunta: siempre es una persona, nunca una IA.

## Reglas principales

| Regla | Por qué |
| --- | --- |
| El flujo alterna un paso del actor y uno del sistema | Muestra la interacción, no el funcionamiento interno |
| El actor inicia y el sistema finaliza | Queda claro dónde empieza y dónde termina |
| Los pasos usan el nombre real del actor | Se puede seguir desde el diagrama |
| Las precondiciones son sólo los casos inmediatos anteriores | Los demás ya están exigidos por ellos |
| Registrar o actualizar no son pasos | El actor no los ve: van en las postcondiciones |
| La numeración es paso.alternativa.subpaso | 6.2.1 dice qué paso reemplaza y cuál de sus alternativas es |
| No van temas abiertos ni interesados | Son trabajo interno del analista |

## Qué no hace

- No dibuja diagramas.
- No incluye la interfaz tentativa, salvo que se pida.

## Archivos

| Archivo | Qué es |
| --- | --- |
| `SKILL.md` | Pasos y reglas |
| `assets/plantilla.md` | El formato, para completar |
| `references/ejemplo.md` | Una especificación terminada, con su resumen |
| `scripts/verificar_especificacion.py` | Controla el formato: alternancia, numeración, autor, tabla y flujos |

Para controlar una a mano: `python scripts/verificar_especificacion.py archivo.md`
