---
name: diagrama-de-clases
description: Hace diagramas de clases de diseño UML según Larman y los patrones GRASP, con el estilo ya aprobado por el usuario. Usar siempre que pida un diagrama de clases, un DCD, resolver un parcial o ejercicio de diseño de software, modelar un enunciado en clases, o corregir uno de esos diagramas, aunque no nombre a Larman ni a GRASP. También para la variante en inglés o según un lenguaje (Java, C#, Python, TypeScript). No usar para diagramas de secuencia, casos de uso o entidad-relación.
---

# Diagramas de clases según Larman y GRASP

El resultado es una imagen PNG con el mismo estilo de `assets/ejemplo-base.png`, la referencia aprobada por el usuario. Si no aclara nada más, va todo en español y con tipos genéricos (Texto, Entero, Booleano, Fecha, Dinero).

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

1. **Leer el enunciado completo.** Anotar sustantivos (clases), reglas (métodos) y lo que no aclara (supuestos). Si falta la consigna, asumir que pide el diagrama de clases de diseño y decirlo.
2. **Asignar responsabilidades** con GRASP, como se explica abajo. Si hay diagrama de casos de uso (DCU), leerlo antes: de ahí salen los métodos de los controladores.
3. **Dibujar** con `scripts/uml.py`. Las funciones están en `references/dibujar.md`.
4. **Corregir hasta que imprima `OK`.** `guardar` avisa por cada regla de estilo que no se cumple y por cada superposición.
5. **Abrir la imagen y mirarla.** El control automático no ve si quedó desprolija o difícil de seguir.
6. **Entregar** el PNG con una explicación corta.

Dibujar sólo lo pedido. Si el usuario comenta un gusto o una regla, tomarla como criterio, no como pedido de empezar otra cosa.

## Asignar responsabilidades

| Pregunta | Patrón | Dónde va |
| --- | --- | --- |
| ¿Quién recibe el evento del sistema? | Controlador | `Controlador...`, uno por grupo de casos de uso. Coordina y delega; no valida ni calcula |
| ¿Quién tiene los datos para resolverlo? | Experto en Información | Esa clase del dominio |
| ¿Quién contiene, registra o tiene los datos para inicializarlo? | Creador | Ese lo crea. Suele ser el todo de una composición |
| ¿Cambia el comportamiento según el tipo? | Polimorfismo | Operación redefinida en las subclases, sin preguntar por el tipo |
| ¿Experto le bajaría la cohesión al dominio? | Fabricación Pura | Clase inventada, por ejemplo un servicio de notificaciones |
| ¿Hay un sistema externo o algo que puede variar? | Indirección, Variaciones Protegidas | Interfaz más un `Adaptador` con el nombre del sistema externo. Si lo hace el propio sistema, como un aviso interno, no hace falta ninguno de los dos |

Usar Bajo Acoplamiento y Alta Cohesión para elegir entre alternativas. Los patrones de las últimas tres filas sólo si el problema los pide, porque de más complican el diseño.

- **Sin gestores**, salvo que los pida: Larman no los usa. Si los pide, son Fabricaciones Puras que coordinan, y el controlador les delega. Las reglas siguen en los expertos.
- **Controlador saturado:** si recibe demasiados eventos, dividirlo en más controladores. Si hace el trabajo, delegarlo.
- **Un actor es una clase sólo si el sistema guarda datos de él.** Un Administrador que se da de alta lo es; el Reloj, no.
- Una subclase se justifica por comportamiento o relaciones distintas, no sólo por el nombre.

## Métodos de los controladores

- **Si hay diagrama de casos de uso (DCU)**, llevan los nombres de los casos de uso: Registrar Devolución es `registrarDevolucion`. Así se puede seguir un caso de un diagrama al otro. Leer `references/controladores-y-dcu.md` y verificarlo siempre.
- **Puede no haber DCU.** En ese caso los nombres salen de los eventos del enunciado. No pedirlo, no hacerlo por cuenta propia y no decir que se verificó.

## Notación

- **Rombo relleno (composición):** la parte depende del todo. **Rombo hueco (agregación):** la parte existe por su cuenta. Dibujarlos siempre que correspondan. Ante la duda, asociación.
- **Toda relación** lleva nombre (tiene, contiene, posee, realiza) y cardinalidad en los dos extremos. Herencia e implementación de interfaz no llevan ninguna de las dos.
- **Cardinalidad completa:** `1`, `0..1`, `0..*`, `1..*`. Nunca `*` solo. Un tope sobre los simultáneos va en el método (`[0..10]`), no en una relación que guarda historial.
- **Sentido de lectura:** lo da la flecha de la línea. El nombre se lee de la clase que sale a la que llega. Sin triángulos junto al nombre.
- **Símbolo de acceso** en cada miembro: `+` público, `-` privado, `#` protegido, `~` de paquete. Nunca la palabra.
- **Clase y operación abstractas** en cursiva.
- **Omitir** constructores y métodos de acceso triviales, y las dependencias por parámetro que llenarían el dibujo de líneas.
- **Referencias abajo a la derecha**, con `referencias(x, y)`.
- **Colores por rol:** violeta controlador, verde dominio, naranja fabricación pura e interfaces, gris enumeraciones.

## Entregar

Nombre de archivo: `diagrama-clases-<tema>.png`, con `-v2`, `-v3` en las correcciones.

Con el diagrama, una respuesta corta y directa, con el resumen primero:
1. Qué es y la idea central, en dos o tres frases.
2. Tabla de responsabilidad, clase y patrón, con el motivo.
3. Dónde chocan dos patrones y qué se priorizó, si pasa.
4. Supuestos sobre lo que el enunciado no aclara.

Si hay DCU, decir si los métodos de los controladores coinciden con los casos de uso y qué se ajustó.

En una corrección alcanza con decir qué cambió. Nombrar las clases, métodos y términos que se agregaron, renombraron o quitaron, porque otros documentos del mismo sistema pueden usarlos.
