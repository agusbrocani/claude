---
name: patrones-gof
description: Reconoce cuándo un problema de diseño encaja en un patrón GoF, lo aplica y lo justifica con el principio GRASP que cumple. Usar siempre que se pregunte qué patrón de diseño conviene, se nombre uno (Adapter, Strategy, State, Composite, Observer, Facade u otro), se pida explicarlos o compararlos, o el problema tenga sistemas externos, varias formas de calcular lo mismo, comportamiento según el estado, grupos tratados como elementos o avisos a varios interesados. No dibuja diagramas.
---

# Patrones GoF

Un GoF se usa sólo si el problema encaja claramente. De más, suma clases y complica el diseño.

## Pasos

1. **Buscar la señal** en el problema, con la tabla de abajo. Sin señal, no proponer ninguno y decirlo.
2. **Leer el patrón candidato** y comprobar que no caiga en su "No".
3. **Aplicarlo:** qué clase del problema cumple cada papel, con los nombres del problema y no los del patrón.
4. **Justificarlo con GRASP:** qué principio cumple y qué mejora frente a no usarlo.
5. **Entregar.**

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

## Entregar

Corto, con el resumen primero:

1. Qué patrón conviene, o que no hace falta ninguno.
2. Qué clase del problema cumple cada papel.
3. Qué principio GRASP lo justifica, y qué costo tiene.
