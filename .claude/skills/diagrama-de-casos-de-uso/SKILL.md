---
name: diagrama-de-casos-de-uso
description: Hace diagramas de casos de uso UML según Larman, con un estilo fijo. Usar siempre que pida un diagrama de casos de uso, identificar actores y casos de uso de un enunciado, modelar include o extend, resolver esa parte de un parcial de diseño o análisis, o corregir uno de esos diagramas, aunque no nombre a Larman. También al cambiar una especificación de caso de uso, para verificar que el diagrama siga coincidiendo. También para la variante en inglés. No usar para diagramas de clases, de secuencia o de actividades.
---

# Diagramas de casos de uso según Larman

El resultado es una imagen PNG con el mismo estilo de `assets/ejemplo-base.png`, la referencia de estilo.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/ejemplo-base.png` | Mirarla antes de dibujar: fija el estilo |
| `references/dibujar.md` | Leerlo al empezar a dibujar: funciones y disposición |
| `scripts/casos_de_uso.py` | Dibuja y controla. Se importa desde acá, sin copiarlo, porque usa las fuentes de `assets/fuentes/`. No hace falta leerlo |
| `scripts/ejemplo_base.py` | Modelo para escribir el script del diagrama |
| `assets/ejemplo-base.resumen.json` | No hace falta leerlo. El script deja uno así junto a cada imagen: qué contiene el diagrama. No se entrega |

## Pasos

1. **Leer el enunciado completo** y anotar lo que no aclara: serán supuestos.
2. **Definir el límite del sistema.** Lo que queda afuera son actores.
3. **Armar la lista actor-objetivo.** De cada objetivo sale un caso de uso. Después repasar los **eventos de afuera** a los que el sistema tiene que reaccionar: muestran casos que ningún actor pide, como un aviso automático.
4. **Buscar relaciones** «include» y «extend», con los criterios de abajo.
5. **Dibujar** con `scripts/casos_de_uso.py`. Las funciones están en `references/dibujar.md`.
6. **Corregir hasta que imprima `OK`.** Avisa por reglas que no se cumplen y por superposiciones. Una `NOTA` es algo para pensar, no un error.
7. **Abrir la imagen y mirarla**, y recién ahí entregar.

Dibujar sólo lo pedido.

## Actores

- **Principal:** inicia el caso de uso para cumplir un objetivo. Va a la izquierda.
- **De apoyo:** le presta un servicio al sistema, como WhatsApp o un servicio de pagos. Va a la derecha.
- **Una persona** se dibuja como monigote. **Lo que no es una persona** va en una caja con «actor».
- Un actor es un **rol**. Si dos tipos de persona tienen los mismos objetivos, es un solo actor: las diferencias de plazos o límites son reglas, no actores.
- Si algo ocurre por el paso del tiempo, como controlar vencimientos, usar un actor `Reloj`. Inicia el caso, así que va a la izquierda, como principal.
- Un servicio **interno** del sistema, como un aviso dentro de la aplicación, no es un actor. Si lo hace un **tercero**, como un servicio de correo, sí: es un actor de apoyo.
- Si el enunciado no nombra a quien hace una tarea, elegir un rol y declararlo como supuesto.

## Casos de uso

- El nombre empieza con un **verbo en infinitivo** y expresa el objetivo: Solicitar Préstamo.
- Nivel de **objetivo de usuario**: algo que se completa de una vez y deja un resultado útil. Validar un dato o calcular una fecha son pasos, no casos de uso. Para reconocerlo, preguntar **para qué** lo hace el actor: si la respuesta es otra cosa que también hace en el sistema, ese es el caso.
- Altas, bajas, cambios y consultas de lo mismo se agrupan en **Gestionar X**.
- Mantenerlo **sencillo**. Para Larman lo importante es el texto de los casos de uso, y el diagrama da el contexto.

## «include» y «extend»

Los estereotipos van siempre así, sin castellanizar. El resto del diagrama va en español.

| | «include» | «extend» |
| --- | --- | --- |
| **Para qué sirve** | No repetir pasos que comparten varios casos | Agregar pasos opcionales sin tocar el caso base |
| **Cuándo ocurre** | Cuando el caso base lo invoca | Sólo si se cumple la condición |
| **La flecha va** | Del caso base al incluido | Del que extiende al caso base |
| **Quién conoce a quién** | El base conoce al incluido | El que extiende conoce al base; el base está completo solo |
| **Cuándo usarlo** | Los pasos se repiten en dos o más casos, o el base es muy largo | El enunciado marca algo opcional: "puede generar", "en caso de" |

Ante la duda, «include» o ninguna. Larman prefiere anotar lo opcional en el texto del caso base, así que usar «extend» sólo si aporta, y decirlo al entregar.

**Punto de extensión:** es una etiqueta corta que nombra un momento del caso base, no una acción ni una condición. El ejemplo de Larman es "Pago".
- En el óvalo del caso base va sólo la etiqueta: `Condición de devolución`.
- Sobre la línea va la misma etiqueta y la condición: `Condición de devolución, si la herramienta está dañada`.
- Usar las palabras del enunciado y escribirla igual en los dos lugares.

Los casos incluidos y los que extienden son de **subfunción** y van en naranja. Si además los inicia un actor por su cuenta, son de objetivo de usuario y van en verde.

## Entregar

Nombre de archivo: `casos-de-uso-<tema>.png`, con `-v2`, `-v3` en las correcciones.

Con el diagrama, una respuesta corta y directa, con el resumen primero:
1. Qué es, en una o dos frases.
2. Lista actor-objetivo en una tabla.
3. Decisiones que se pueden discutir, con el motivo.
4. Supuestos sobre lo que el enunciado no aclara.

En una corrección alcanza con decir qué cambió. Nombrar los actores, casos y relaciones que se agregaron, renombraron o quitaron, porque otros documentos del mismo sistema pueden usarlos.
