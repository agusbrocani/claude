# Correspondencias entre diagramas

Única fuente del mapeo entre el diagrama de casos de uso (DCU), la especificación, el diagrama de clases, el de secuencia y el de estados.

## Qué corresponde a qué

| Elemento | DCU | Especificación | Clases | Secuencia |
| --- | --- | --- | --- | --- |
| Nombre del caso de uso | Óvalo | Nombre y paso 1; precondiciones y casos incluidos de otros casos | Método del controlador con el mismo nombre | Título, letra por letra, y el primer mensaje del actor |
| Gestionar X (ABM) | Un solo óvalo | Alta en el flujo normal; modificación y baja en alternativos | Un método por operación, todos en el mismo controlador | Un solo diagrama, con un mensaje del actor por operación |
| Actor que inicia | Actor unido al caso | Actor principal, y su nombre en los pasos | Clase sólo si el sistema guarda datos de él | El actor, que envía los mensajes al controlador |
| Otro actor | Actor unido al caso | Actor secundario, si es obligatorio para finalizarlo. Si participa sólo en un alternativo, se lo nombra ahí | Clase sólo si el sistema guarda datos de él | No aparece |
| Sistema externo, de un tercero | Actor en caja, unido al caso que lo usa | *[Se incluye comunicación con...]* en el paso, y un alternativo por si falla | Interfaz y `Adaptador` con su nombre | El adaptador o su interfaz recibe el último mensaje |
| Servicio interno, como un aviso en la aplicación | Nada, o un caso de subfunción si se repite | Lo que ve el actor, sin aclaración | Clase o servicio propio, sin interfaz ni adaptador | Objeto que recibe el mensaje |
| «include» | Flecha del base al incluido | Casos incluidos y *[Se incluye...]* en su paso; el incluido es Tipo Include | Sin método en el controlador: lo resuelven los objetos en los que delega | Mensajes marcados con su nombre, dentro del caso que lo usa. También los que incluye el incluido |
| «extend» | Etiqueta en el óvalo base; flecha con la etiqueta y la condición | Puntos de extensión con la misma etiqueta y su paso; el que extiende es Tipo Extend | Igual que «include». Los datos que ingresa un actor son parámetros del método del caso base | Igual que «include», con la condición en el mensaje |
| Caso incluido que además inicia un actor | De objetivo de usuario, unido a ese actor | Tipo Base | Con método en el controlador | Con diagrama propio, y marcado en el del caso que lo incluye |
| Datos que ingresa o elige el actor | No aparece | Pasos del actor | Parámetros del método del controlador | Parámetros del mensaje del actor, los mismos del método |
| Datos que muestra o carga el sistema | No aparece | Pasos del sistema | Algún atributo u operación los da. Si no se ve cómo llegan al actor, una consulta en el controlador del caso | Retorno al actor: lo que devuelve el método, u `ok` si no devuelve nada |
| Registros y cambios de estado | No aparece | Postcondiciones | Clase, atributo o valor de enumeración | Mensaje que crea el objeto o lo cambia |
| Reglas y casos especiales | Condición del «extend» | Flujos alternativos | Operación de la clase experta | Condición del mensaje, o un `alt` si son caminos que se excluyen |
| Algo que se repite | No aparece | *Para cada*, con sus pasos numerados adentro | Relación con cardinalidad de varios, u operación de quien tiene la colección | Marco `loop` alrededor de los mensajes |
| Términos del dominio | Iguales en todos | Iguales en todos | Iguales en todos | Iguales en todos |

Entre clases y secuencia hay además un mapeo propio:

| Secuencia | Clases |
| --- | --- |
| Objeto | Clase, nunca una enumeración |
| Mensaje | Método de la clase que lo recibe, propio o heredado, con los mismos parámetros en el mismo orden, y accesible para quien lo envía |
| Retorno, la flecha punteada | Lo que devuelve el método: la clase, el tipo del dato, u `ok` si no devuelve nada. Si después participa como objeto, es de esa clase |
| Mensaje asíncrono | Método de una clase activa, si corre en su propio hilo. Que lo sea tiene que estar también en el código |
| Quien envía conoce a quien recibe | Relación entre las dos clases. Si no hay, lo recibió como parámetro o retorno |
| `create`, y su retorno con el nombre de la clase | La clase no es abstracta, se llama en PascalCase y se relaciona con la que la crea o es lo que devuelve uno de sus métodos. Los parámetros son atributos suyos u objetos con los que se relaciona |

El de estados se corresponde así con los demás:

| Estados | Los demás |
| --- | --- |
| Título | Clases: la clase, igual. Si es de un caso de uso, su nombre en el DCU |
| Estado | Clases: un valor de la enumeración de su atributo de estado, y todos los valores están en el diagrama. Especificación: el estado que nombran las postcondiciones y las precondiciones |
| Estado compuesto | Nada: agrupa a otros, y no es un valor de la enumeración |
| Evento | Clases: método de la clase, propio o heredado, con los mismos parámetros. En el de un caso de uso, método de un controlador. Secuencia: el mensaje que recibe ese objeto |
| Evento de tiempo | DCU: el Reloj, si algún caso lo inicia |
| Condición | Especificación: el flujo normal o el alternativo en el que ocurre. Secuencia: la condición del mensaje |
| Acción | Especificación: una postcondición. Secuencia: los mensajes que envía el objeto al recibir el evento |

**Si el estado se resuelve con el patrón State**, el mismo cambio se ve en los tres:

| Clases | Estados | Secuencia |
| --- | --- | --- |
| Subclase concreta de la clase base del estado | Estado, con el mismo nombre | Objeto de esa subclase, no de la base: de cuál sea depende lo que sigue |
| Subclase abstracta que agrupa a otras | Estado compuesto, con el mismo nombre | No aparece: es abstracta |
| Método que la subclase redefine | Evento que sale de ese estado, o del compuesto | Mensaje que el objeto le delega a su estado, con el mismo nombre |
| Método que no redefine: la base lo rechaza | No sale ese evento | No aparece, o como un camino de error |
| Lo que devuelve ese método: el estado que sigue | A dónde llega la transición | `create` del estado que sigue, y el retorno al objeto |
| Métodos del objeto que llama el estado | Acción de la transición | Mensajes del estado al objeto, antes del `create` |

El orden entre casos no se dibuja en el DCU: de una precondición sólo se verifica que ese caso exista. El estado que nombra tiene que salir de las postcondiciones de ese caso, y ser un atributo o valor de alguna clase.

## Qué revisar ante cada cambio

La última columna dice si lo detecta `verificar_sistema.py`. Lo que no, hay que leerlo.

| Cambio | Qué revisar en los demás | Lo detecta |
| --- | --- | --- |
| Actor agregado, quitado o renombrado | DCU: actor y líneas. Especificación: tabla, descripción, pasos y postcondiciones, en todos los casos donde participa. Secuencia: el actor, en los casos que inicia | Sí |
| Actor renombrado que también es clase o tiene su ABM | Además, la clase, sus métodos y el nombre del Gestionar X | Con `--viejo` |
| Caso de uso nuevo | Especificación: la suya; **si pasa a ser precondición inmediata de otro**; si queda en el medio de dos, reemplaza a la anterior. Clases: su método. Secuencia: la suya, si hay diagrama de clases | Que falte, sí. Si es precondición de otro, no: preguntar |
| Caso de uso renombrado | Especificación: la suya, y precondiciones, casos incluidos y aclaraciones de las demás. Clases: el método. Secuencia: el título, el archivo y el primer mensaje; en las demás, la marca del include o extend | Sí |
| Caso o relación que se quita | Toda mención; qué precondición lo reemplaza; el método que queda sin caso. Secuencia: borrar la del caso, o la marca y sus mensajes | Sí |
| «include» nuevo | DCU: óvalo y flecha. Especificación: tabla y paso; que el base no repita los pasos del incluido. Clases: que algún objeto lo resuelva. Secuencia: los mensajes y su marca, en todos los casos que llegan a él | Los pasos repetidos y las clases, no |
| «extend» o etiqueta, nuevo o renombrado | La misma etiqueta en el óvalo, la flecha, la tabla y el paso; que el caso base siga completo sin él. **Los pasos y datos del que extiende van en su propia especificación**: si el base tiene la suya, escribirla. Clases: dónde se guardan esos datos. Secuencia: sus mensajes, con la condición y la marca | La etiqueta y la marca, sí. Lo demás, no |
| Un extend pasa a include, o al revés | DCU: flecha y etiqueta. Especificación: tipo de uno, tabla y paso del otro. Un include ocurre cada vez que el base llega a su paso: que no dependa de que el actor quiera. Secuencia: la marca y la condición | Sí |
| Un caso incluido pasa a iniciarlo un actor | Lo de la tabla de arriba, en todos | Sí |
| Algo interno pasa a un tercero | DCU: actor. Especificación: secundario si es obligatorio, aclaración y alternativo por si falla. Clases: interfaz y adaptador. Secuencia: que el mensaje llegue al adaptador | El alternativo, no |
| Un tercero pasa a ser interno | Quitar todo lo anterior, también el alternativo de la falla | El alternativo, no |
| Cambia el proveedor externo | DCU: nombre del actor. Especificación: tabla y aclaración. Clases: sólo el adaptador; la interfaz queda igual. Secuencia: el adaptador, si es el que aparece | Sí |
| Operación de un ABM agregada o quitada | Especificación: su alternativo, y la postcondición. Clases: el método. DCU: nada. Secuencia: su mensaje del actor | No |
| Dato nuevo en un paso | Clases: si se ingresa, parámetro y dónde se guarda. Si se muestra, quién lo devuelve. Secuencia: el parámetro, en cada mensaje por el que pasa | No |
| Postcondición nueva o cambiada | Clases: qué clase, atributo o estado la refleja. Especificación: el estado de las precondiciones que nombran a ese caso. Secuencia: qué mensaje la cumple | No |
| Método de controlador nuevo o renombrado | DCU: su caso de uso. Si es una consulta u otro evento de un caso, Especificación: el paso que la necesita. Si no hay ninguno, sobra el método o falta el caso: preguntar. Secuencia: el mensaje del actor en ese caso | Sí |
| Método de otra clase, firma, relación o herencia que cambia | Secuencia y estados: todos los que lo usan. Volver a correr su script contra el nuevo resumen de clases, que controla cada mensaje y cada evento | Sí |
| Mensaje nuevo o cambiado en una secuencia | Clases: el método, sus parámetros, su retorno y la relación. Si falta alguno, decidir si se agrega en clases o si el mensaje va a otro objeto. Especificación: que siga cumpliendo el flujo y las postcondiciones | Lo de clases, sí |
| Una clase pasa a ser activa, o deja de serlo | Secuencia: el objeto, con su doble línea, y si sus mensajes son asíncronos | La doble línea, sí |
| El estado pasa de una enumeración a State, o al revés | Clases: la enumeración por la clase base y sus subclases, sin dejar las dos. Estados: los nombres, iguales a las subclases. Secuencia: el objeto le delega a su estado, en todas donde participa | Sí |
| Una subclase de State redefine un método más, o uno menos | Estados: el evento que sale de ese estado. Secuencia: a qué estado se le envía | Sí |
| Clase, atributo o estado renombrado | El mismo término en los nombres de los casos y en los textos. Estados: el título o el estado | Estados, sí. Los textos, con `--viejo` |
| Estado agregado o quitado | Clases: el valor de la enumeración, o la subclase si es con State, y qué métodos redefine. Estados: qué evento lleva a él y cuál lo saca. Especificación: la postcondición que lo deja y las precondiciones que lo nombran. Secuencia: el mensaje que lo cambia | Entre clases y estados, sí |
| Transición, condición o acción que cambia | Especificación: el flujo, el alternativo o la postcondición de ese caso. Secuencia: la condición o los mensajes. Clases: el método, si es un evento nuevo | Lo de clases, sí |
