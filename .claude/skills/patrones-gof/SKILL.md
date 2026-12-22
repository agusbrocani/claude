---
name: patrones-gof
description: Reconoce cuándo un problema de diseño encaja en un patrón GoF, lo aplica, evalúa si conviene combinarlo con otro y lo justifica con el principio GRASP que cumple. Usar siempre que se pregunte qué patrón de diseño conviene, se nombre uno (Adapter, Strategy, State, Composite, Observer, Facade u otro), se pida explicarlos, compararlos o combinarlos, o el problema tenga sistemas externos, varias formas de calcular lo mismo, comportamiento según el estado, grupos tratados como elementos o avisos a varios interesados. No dibuja diagramas.
---

# Patrones GoF

Cuando se identifica un problema común, se aplica el patrón que le corresponde. Sin un problema identificado no va ninguno: de más, suma clases y complica el diseño.

## Pasos

1. **Buscar la señal** en el problema, con la tabla de abajo. Sin señal, no proponer ninguno y decirlo.
2. **Leer el patrón candidato** y comprobar que no caiga en su "No".
3. **Aplicarlo:** qué clase del problema cumple cada papel, con los nombres del problema y no los del patrón.
4. **Evaluar si conviene combinarlo** con otro.
5. **Ajustarlo al lenguaje**, si se conoce.
6. **Justificarlo con GRASP:** qué principio cumple y qué mejora frente a no usarlo.
7. **Entregar.**

## Señales

| Señal en el problema | Candidato |
| --- | --- |
| Un sistema externo, de un tercero | Adapter |
| Varias formas de calcular o decidir lo mismo, que se eligen o cambian | Strategy |
| Un objeto se comporta distinto según su estado | State |
| Un grupo se trata igual que un elemento | Composite |
| Varios tienen que enterarse de un cambio, sin que quien cambia los conozca | Observer |
| Hay que usar un subsistema complejo desde muchos lados | Facade |

Si encaja otro GoF, usarlo con la misma condición. Si hay duda, no usarlo y mencionarlo como alternativa.

## Los patrones

### Adapter

- **Lo pide:** un sistema externo con una interfaz propia, que puede cambiar o reemplazarse.
- **Cómo queda:** una interfaz con lo que el sistema necesita, y un `Adaptador` con el nombre del externo que la implementa.
- **GRASP:** Indirección, Variaciones Protegidas y Polimorfismo.
- **No:** si lo hace el propio sistema.

### Strategy

- **Lo pide:** varias formas de calcular lo mismo, que se eligen en el momento o cambian con el tiempo, como políticas de precio.
- **Cómo queda:** una interfaz con la operación, una clase por forma de calcular, y el objeto que la usa guarda una.
- **GRASP:** Polimorfismo y Variaciones Protegidas.
- **No:** si sólo cambia un valor. Tampoco si la variante es parte de lo que el objeto es y no cambia: ahí alcanza con subclases.

### State

- **Lo pide:** el mismo pedido se resuelve distinto según el estado, y los condicionales por estado se repiten en varias operaciones.
- **Cómo queda:** una clase abstracta de estado con esas operaciones, una subclase por estado, y el objeto delega en el actual.
- **GRASP:** Polimorfismo y Alta Cohesión.
- **No:** si el estado sólo se consulta o tiene pocas reglas. Alcanza con una enumeración.

### Composite

- **Lo pide:** elementos y grupos de elementos que se usan igual, como un producto y un combo.
- **Cómo queda:** una clase abstracta común; el grupo contiene elementos de ese tipo común y resuelve la operación recorriéndolos.
- **GRASP:** Polimorfismo y Experto en Información.
- **No:** si el grupo no se usa en el lugar de un elemento. Es una composición común.

### Observer

- **Lo pide:** un cambio que interesa a varios, cuando quien cambia no debería conocerlos.
- **Cómo queda:** una interfaz de observador; el observado guarda la lista y avisa a todos.
- **GRASP:** Bajo Acoplamiento y Variaciones Protegidas.
- **No:** si hay un único interesado y es fijo. Una llamada directa es más clara.

### Facade

- **Lo pide:** un subsistema de varias clases que se usa desde muchos lados.
- **Cómo queda:** una clase con las pocas operaciones que se necesitan, que delega en el subsistema.
- **GRASP:** Indirección y Bajo Acoplamiento.
- **No:** si es un controlador. El controlador recibe eventos de afuera; una fachada simplifica algo de adentro.

## Combinar patrones

Es habitual: un patrón resuelve un problema y deja a la vista otro.

| Situación | Combinación | Qué resuelve cada uno |
| --- | --- | --- |
| Varias políticas que se aplican juntas, como descuentos acumulables | Strategy y Composite | Strategy, cada política. Composite, tratar varias como una |
| Varios proveedores externos, y se elige cuál usar | Adapter y una fábrica | Adapter, la interfaz común. La fábrica, crear el que corresponde |
| La estrategia se elige según una regla | Strategy y una fábrica | La fábrica tiene la regla, y quien usa la estrategia no la conoce |
| Hay que avisar cuando un objeto cambia de estado | State y Observer | State, el comportamiento. Observer, el aviso |
| Un subsistema complejo que además es externo | Facade y Adapter | Facade simplifica. Adapter aísla al proveedor |

- **Cada patrón resuelve un problema distinto.** Si al sacar uno no se pierde nada, sobra.
- **Sumarlos de a uno**, empezando por el problema principal.
- Una misma clase puede cumplir un papel en más de un patrón. Decirlo al entregar.

## Según el lenguaje

El problema y la justificación no cambian; a veces cambia cuánto hay que escribir.

- **Si las funciones se pasan como valor** (lambdas en Java, `Func` en C#, funciones en TypeScript y Python), una Strategy de una sola operación y sin datos propios puede ser una función.
- **Si el lenguaje trae el mecanismo**, usarlo: en C#, los eventos ya resuelven Observer.
- **Si las enumeraciones tienen comportamiento**, como en Java, un State simple puede ser una.

Sin lenguaje definido, la forma con clases.

## Entregar

Corto, con el resumen primero:

1. Qué patrón conviene, o que no hace falta ninguno. Si es una combinación, qué problema resuelve cada uno.
2. Qué clase del problema cumple cada papel.
3. Qué principio GRASP lo justifica, y qué costo tiene.
