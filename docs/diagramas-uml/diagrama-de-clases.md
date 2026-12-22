# diagrama-de-clases

Dibuja el diagrama de clases de diseño de un sistema, con las responsabilidades asignadas según GRASP.

![Ejemplo](../../plugins/diagramas-uml/skills/diagrama-de-clases/assets/ejemplo-base.png)

## Cómo pedirla

- "Hacé el diagrama de clases de este parcial"
- "Hacelo en Java"
- "Pasámelo a inglés"
- "¿Esto es composición o agregación?"

## Qué necesita y qué entrega

| Necesita | Entrega |
| --- | --- |
| Un enunciado. Si hay diagrama de casos de uso, lo usa para nombrar los métodos de los controladores | Una imagen PNG, qué patrón justifica cada decisión y los supuestos |

## Reglas principales

| Regla | Por qué |
| --- | --- |
| Rombo relleno si la parte depende del todo; hueco si existe por su cuenta | Es la diferencia entre composición y agregación |
| Toda relación tiene nombre y cardinalidad completa, nunca un `*` solo | Sin eso no se puede leer ni programar |
| El sentido de lectura lo da la flecha | No hacen falta triángulos junto al nombre |
| El controlador coordina y delega | Las reglas van en la clase que tiene los datos (Experto) |
| No hay gestores, salvo que se pidan | Larman no los usa: lo que sobra va a los expertos o a una Fabricación Pura |
| Un tercero se usa con una interfaz y un adaptador | Cambiar de proveedor no afecta al resto |
| Un actor es clase sólo si el sistema guarda datos de él | El Reloj inicia casos, pero no hay nada que guardar |

## Variantes

- **En inglés:** clases, miembros y relaciones.
- **Según un lenguaje** (Java, C#, TypeScript o Python): tipos reales, parámetros y retornos completos, sin ñ ni tildes.

## Qué no hace

- No genera el código de las clases.
- No dibuja diagramas de secuencia ni de base de datos.

## Archivos

| Archivo | Qué es |
| --- | --- |
| `SKILL.md` | Pasos, patrones y notación |
| `references/controladores-y-dcu.md` | Cómo nombrar los métodos si hay diagrama de casos de uso |
| `references/variantes.md` | Inglés y lenguajes de programación |
| `references/dibujar.md` | Funciones del script y disposición |
| `scripts/uml.py` | Dibuja, y avisa si algo no cumple o se superpone |
| `scripts/ejemplo_base.py` | El ejemplo de la imagen |
| `assets/` | Imagen de referencia, su resumen y las fuentes |
