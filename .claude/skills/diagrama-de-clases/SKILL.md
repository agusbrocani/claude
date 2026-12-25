---
name: diagrama-de-clases
description: Dibuja diagramas de clases de diseño UML con un estilo fijo, con sus relaciones, cardinalidades y referencias. Usar siempre que pida un diagrama de clases, un DCD, pasar a diagrama un enunciado, un parcial o un diseño, o corregir uno de esos diagramas, aunque no nombre a UML. También para la variante en inglés o según un lenguaje (Java, C#, Python, TypeScript). No decide qué patrones usar. No usar para diagramas de secuencia, casos de uso o entidad-relación.
---

# Diagramas de clases

Dibuja un diseño, no lo decide. El resultado es una imagen PNG con el mismo estilo de `assets/ejemplo-base.png`, la referencia de estilo. Si no aclara nada más, va todo en español y con tipos genéricos (Texto, Entero, Booleano, Fecha, Dinero).

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/ejemplo-base.png` | Mirarla antes de dibujar: fija el estilo |
| `references/dibujar.md` | Leerlo al empezar a dibujar: funciones y disposición |
| `references/controladores-y-dcu.md` | Leerlo sólo si hay diagrama de casos de uso |
| `references/variantes.md` | Leerlo sólo si lo pide en inglés o según un lenguaje |
| `scripts/uml.py` | Dibuja y controla. Se importa desde acá, sin copiarlo, porque usa las fuentes de `assets/fuentes/`. No hace falta leerlo |
| `scripts/ejemplo_base.py` | Modelo para escribir el script del diagrama |
| `assets/ejemplo-base.resumen.json` | No hace falta leerlo. El script deja uno así junto a cada imagen: qué contiene el diagrama. No se entrega |

## Pasos

1. **Partir de un diseño:** clases, responsabilidades y su justificación. Si ya está definido, dibujarlo tal cual; si algo no cierra, decirlo en lugar de cambiarlo. Si sólo hay un enunciado, definir antes el diseño, con cada responsabilidad justificada con GRASP.
2. **Nombrar los métodos de los controladores.** Si hay diagrama de casos de uso (DCU), salen de ahí.
3. **Dibujar** con `scripts/uml.py`. Las funciones están en `references/dibujar.md`.
4. **Corregir hasta que imprima `OK`.** `guardar` avisa por cada regla que no se cumple, por lo que no cierra en el conjunto y por cada superposición. Una `NOTA` es algo para pensar, no un error.
5. **Abrir la imagen y mirarla**, y repasar la Revisión.
6. **Entregar** el PNG con una explicación corta.

Dibujar sólo lo pedido. Si el usuario comenta un gusto o una regla, tomarla como criterio, no como pedido de empezar otra cosa.

## Métodos de los controladores

- **Si hay diagrama de casos de uso (DCU)**, llevan los nombres de los casos de uso: Registrar Devolución es `registrarDevolucion`. Así se puede seguir un caso de un diagrama al otro. Leer `references/controladores-y-dcu.md` y verificarlo siempre.
- **Puede no haber DCU.** En ese caso los nombres salen de los eventos del enunciado. No pedirlo, no hacerlo por cuenta propia y no decir que se verificó.

## Qué mostrar

- **Un solo punto de vista: el diseño.** No mezclarlo con conceptos del negocio que no van a ser clases, ni con detalles de cómo se guardan los datos.
- **Atributo o relación, nunca las dos.** Un valor simple (texto, número, fecha, dinero, enumeración) es un atributo. Si el tipo es una clase del diagrama, es una relación: repetirla como atributo dice lo mismo dos veces.
- **Dato que se calcula** a partir de otros: con una barra adelante, `- /total: Dinero`, sólo si aclara algo. Si no, alcanza con el método.
- **Entre llaves**, sólo la regla que el dibujo no llega a decir: `{ordenada}`, `{devuelve 7}`.
- **Las operaciones que importan.** Las que se deducen de los atributos no van.
- **Lo justo de notación.** Un símbolo poco común se usa sólo si evita una confusión.

## Notación

- **Rombo relleno (composición):** la parte depende del todo. **Rombo hueco (agregación):** la parte existe por su cuenta. Dibujarlos siempre que correspondan. Ante la duda, asociación. En una composición, la parte es de un solo todo a la vez: de ese lado va `1` o `0..1`.
- **Toda relación** lleva nombre (tiene, contiene, posee, realiza) y cardinalidad en los dos extremos. Herencia e implementación de interfaz no llevan ninguna de las dos.
- **Cardinalidad completa:** `1`, `0..1`, `0..*`, `1..*`. Nunca `*` solo. Un tope sobre los simultáneos va en el método (`[0..10]`), no en una relación que guarda historial.
- **Sentido de lectura:** lo da la flecha de la línea. El nombre se lee de la clase que sale a la que llega. Sin triángulos junto al nombre.
- **Símbolo de acceso** en cada miembro: `+` público, `-` privado, `#` protegido, `~` de paquete. Nunca la palabra.
- **Clase y operación abstractas** en cursiva. **Miembro de la clase**, no de cada objeto (`static`), subrayado. **Clase activa**, la que corre en su propio hilo, con doble línea a los costados.
- **Omitir** constructores, getters y setters, que se dan por hechos y las referencias lo aclaran, y las dependencias por parámetro que llenarían el dibujo de líneas.
- **Referencias abajo a la derecha**, con `referencias(x, y)`. Muestran sólo lo que el diagrama usa.
- **Colores por rol:** violeta controlador, verde dominio, naranja fabricación pura e interfaces, gris enumeraciones.

## Revisión

Lo que el script no ve:

- [ ] Cada relación se lee como una oración que tiene sentido: "Gimnasio ofrece Plan"
- [ ] Cada cardinalidad es cierta en los dos sentidos, también al principio, cuando todavía no hay nada cargado
- [ ] Está todo lo que define el diseño, con los mismos nombres, y nada de más
- [ ] Se sigue con la vista sin perderse

## Entregar

Nombre de archivo: `diagrama-clases-<tema>.png`, con `-v2`, `-v3` en las correcciones.

Con el diagrama, una respuesta corta y directa, con el resumen primero:
1. Qué es y la idea central, en dos o tres frases.
2. La justificación del diseño: responsabilidad, clase, patrón y motivo.
3. Supuestos sobre lo que el enunciado no aclara.

Si hay DCU, decir si los métodos de los controladores coinciden con los casos de uso y qué se ajustó.

En una corrección alcanza con decir qué cambió. Nombrar las clases, métodos y términos que se agregaron, renombraron o quitaron, porque otros documentos del mismo sistema pueden usarlos.
