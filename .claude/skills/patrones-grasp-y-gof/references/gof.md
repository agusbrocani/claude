# Patrones GoF

Para cada uno: qué lo pide, cómo queda, qué GRASP lo justifica y cuándo no usarlo.

## Adapter

- **Lo pide:** un sistema externo con una interfaz propia, que puede cambiar o reemplazarse.
- **Cómo queda:** una interfaz con lo que el sistema necesita, y un `Adaptador` con el nombre del externo que la implementa.
- **GRASP:** Indirección, Variaciones Protegidas y Polimorfismo.
- **No:** si lo hace el propio sistema.

## Strategy

- **Lo pide:** varias formas de calcular lo mismo, que se eligen en el momento o cambian con el tiempo, como políticas de precio.
- **Cómo queda:** una interfaz con la operación, una clase por forma de calcular, y el objeto que la usa guarda una.
- **GRASP:** Polimorfismo y Variaciones Protegidas.
- **No:** si sólo cambia un valor. Tampoco si la variante es parte de lo que el objeto es y no cambia: ahí alcanza con subclases.

## State

- **Lo pide:** el mismo pedido se resuelve distinto según el estado, y los condicionales por estado se repiten en varias operaciones.
- **Cómo queda:** una clase abstracta de estado con esas operaciones, una subclase por estado, y el objeto delega en el actual.
- **GRASP:** Polimorfismo y Alta Cohesión.
- **No:** si el estado sólo se consulta o tiene pocas reglas. Alcanza con una enumeración.

## Composite

- **Lo pide:** elementos y grupos de elementos que se usan igual, como un producto y un combo.
- **Cómo queda:** una clase abstracta común; el grupo contiene elementos de ese tipo común y resuelve la operación recorriéndolos.
- **GRASP:** Polimorfismo y Experto en Información.
- **No:** si el grupo no se usa en el lugar de un elemento. Es una composición común.

## Observer

- **Lo pide:** un cambio que interesa a varios, cuando quien cambia no debería conocerlos.
- **Cómo queda:** una interfaz de observador; el observado guarda la lista y avisa a todos.
- **GRASP:** Bajo Acoplamiento y Variaciones Protegidas.
- **No:** si hay un único interesado y es fijo. Una llamada directa es más clara.

## Facade

- **Lo pide:** un subsistema de varias clases que se usa desde muchos lados.
- **Cómo queda:** una clase con las pocas operaciones que se necesitan, que delega en el subsistema.
- **GRASP:** Indirección y Bajo Acoplamiento.
- **No:** si es un controlador. El controlador recibe eventos de afuera; una fachada simplifica algo de adentro.
