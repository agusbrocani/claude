# diagrama-de-casos-de-uso

Dibuja el diagrama de casos de uso de un sistema: actores, casos, «include» y «extend», según Larman.

![Ejemplo](../../plugins/diagramas-uml/skills/diagrama-de-casos-de-uso/assets/ejemplo-base.png)

## Cómo pedirla

- "Hacé el diagrama de casos de uso de este enunciado"
- "¿Quiénes son los actores?"
- "Agregá un extend a Registrar Devolución"
- "Pasámelo a inglés"

## Qué necesita y qué entrega

| Necesita | Entrega |
| --- | --- |
| Un enunciado, o la lista de actores y objetivos | Una imagen PNG, la lista de actores y objetivos, y los supuestos |

## Reglas principales

| Regla | Por qué |
| --- | --- |
| Un actor es un rol, no una persona | Si dos tipos de persona tienen los mismos objetivos, es un solo actor |
| Cada caso es un objetivo que se completa de una vez | Validar un dato es un paso, no un caso de uso |
| Altas, bajas y modificaciones van en un Gestionar X | Mantiene el diagrama sencillo |
| Lo que ocurre por el paso del tiempo lo inicia el Reloj | Todo caso tiene quien lo inicie |
| Un tercero es un actor; un servicio interno, no | El límite del sistema separa lo que se construye de lo que se usa |
| «include» para no repetir pasos; «extend» para agregar opcionales | Ante la duda, include o ninguno, como prefiere Larman |
| El punto de extensión es una etiqueta corta | Nombra un momento del caso base, no una acción ni una condición |

## Qué no hace

- No describe los pasos de cada caso: eso es la [especificación](especificacion-de-casos-de-uso.md).
- No muestra en qué orden se usan los casos, porque el diagrama no lo expresa.

## Archivos

| Archivo | Qué es |
| --- | --- |
| `SKILL.md` | Pasos y criterios |
| `references/dibujar.md` | Funciones del script y cómo ubicar los elementos |
| `scripts/casos_de_uso.py` | Dibuja, y avisa si algo no cumple o se superpone |
| `scripts/ejemplo_base.py` | El ejemplo de la imagen |
| `assets/` | Imagen de referencia, su resumen y las fuentes |
