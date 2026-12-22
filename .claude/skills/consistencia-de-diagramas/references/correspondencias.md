# Correspondencias entre diagramas

Única fuente del mapeo entre el diagrama de casos de uso (DCU), la especificación y el diagrama de clases.

## Qué corresponde a qué

| Elemento | DCU | Especificación | Clases |
| --- | --- | --- | --- |
| Nombre del caso de uso | Óvalo | Nombre y paso 1; precondiciones y casos incluidos de otros casos | Método del controlador con el mismo nombre |
| Gestionar X (ABM) | Un solo óvalo | Alta en el flujo normal; modificación y baja en alternativos | Un método por operación, todos en el mismo controlador |
| Actor que inicia | Actor unido al caso | Actor principal, y su nombre en los pasos | Clase sólo si el sistema guarda datos de él |
| Otro actor | Actor unido al caso | Actor secundario, si es obligatorio para finalizarlo. Si participa sólo en un alternativo, se lo nombra ahí | Clase sólo si el sistema guarda datos de él |
| Sistema externo, de un tercero | Actor en caja, unido al caso que lo usa | *[Se incluye comunicación con...]* en el paso, y un alternativo por si falla | Interfaz y `Adaptador` con su nombre |
| Servicio interno, como un aviso en la aplicación | Nada, o un caso de subfunción si se repite | Lo que ve el actor, sin aclaración | Clase o servicio propio, sin interfaz ni adaptador |
| «include» | Flecha del base al incluido | Casos incluidos y *[Se incluye...]* en su paso; el incluido es Tipo Include | Sin método en el controlador: lo resuelven los objetos en los que delega |
| «extend» | Etiqueta en el óvalo base; flecha con la etiqueta y la condición | Puntos de extensión con la misma etiqueta y su paso; el que extiende es Tipo Extend | Igual que «include». Los datos que ingresa un actor son parámetros del método del caso base |
| Caso incluido que además inicia un actor | De objetivo de usuario, unido a ese actor | Tipo Base | Con método en el controlador |
| Datos que ingresa o elige el actor | No aparece | Pasos del actor | Parámetros del método del controlador |
| Datos que muestra o carga el sistema | No aparece | Pasos del sistema | Algún atributo u operación los da. Si no se ve cómo llegan al actor, una consulta en el controlador del caso |
| Registros y cambios de estado | No aparece | Postcondiciones | Clase, atributo o valor de enumeración |
| Reglas y casos especiales | Condición del «extend» | Flujos alternativos | Operación de la clase experta |
| Términos del dominio | Iguales en todos | Iguales en todos | Iguales en todos |

El orden entre casos no se dibuja en el DCU: de una precondición sólo se verifica que ese caso exista. El estado que nombra tiene que salir de las postcondiciones de ese caso, y ser un atributo o valor de alguna clase.

## Qué revisar ante cada cambio

La última columna dice si lo detecta `verificar_sistema.py`. Lo que no, hay que leerlo.

| Cambio | Qué revisar en los demás | Lo detecta |
| --- | --- | --- |
| Actor agregado, quitado o renombrado | DCU: actor y líneas. Especificación: tabla, descripción, pasos y postcondiciones, en todos los casos donde participa | Sí |
| Actor renombrado que también es clase o tiene su ABM | Además, la clase, sus métodos y el nombre del Gestionar X | Con `--viejo` |
| Caso de uso nuevo | Especificación: la suya; **si pasa a ser precondición inmediata de otro**; si queda en el medio de dos, reemplaza a la anterior. Clases: su método | Que falte, sí. Si es precondición de otro, no: preguntar |
| Caso de uso renombrado | Especificación: la suya, y precondiciones, casos incluidos y aclaraciones de las demás. Clases: el método | Sí |
| Caso o relación que se quita | Toda mención; qué precondición lo reemplaza; el método que queda sin caso | Sí |
| «include» nuevo | DCU: óvalo y flecha. Especificación: tabla y paso; que el base no repita los pasos del incluido. Clases: que algún objeto lo resuelva | Los pasos repetidos y las clases, no |
| «extend» o etiqueta, nuevo o renombrado | La misma etiqueta en el óvalo, la flecha, la tabla y el paso; que el caso base siga completo sin él. **Los pasos y datos del que extiende van en su propia especificación**: si el base tiene la suya, escribirla. Clases: dónde se guardan esos datos | La etiqueta, sí. Lo demás, no |
| Un extend pasa a include, o al revés | DCU: flecha y etiqueta. Especificación: tipo de uno, tabla y paso del otro. Un include ocurre cada vez que el base llega a su paso: que no dependa de que el actor quiera | Sí |
| Un caso incluido pasa a iniciarlo un actor | Lo de la tabla de arriba, en todos | Sí |
| Algo interno pasa a un tercero | DCU: actor. Especificación: secundario si es obligatorio, aclaración y alternativo por si falla. Clases: interfaz y adaptador | El alternativo, no |
| Un tercero pasa a ser interno | Quitar todo lo anterior, también el alternativo de la falla | El alternativo, no |
| Cambia el proveedor externo | DCU: nombre del actor. Especificación: tabla y aclaración. Clases: sólo el adaptador; la interfaz queda igual | Sí |
| Operación de un ABM agregada o quitada | Especificación: su alternativo, y la postcondición. Clases: el método. DCU: nada | No |
| Dato nuevo en un paso | Clases: si se ingresa, parámetro y dónde se guarda. Si se muestra, quién lo devuelve | No |
| Postcondición nueva o cambiada | Clases: qué clase, atributo o estado la refleja. Especificación: el estado de las precondiciones que nombran a ese caso | No |
| Método de controlador nuevo o renombrado | DCU: su caso de uso. Si es una consulta u otro evento de un caso, Especificación: el paso que la necesita. Si no hay ninguno, sobra el método o falta el caso: preguntar | Sí |
| Clase, atributo o estado renombrado | El mismo término en los nombres de los casos y en los textos | Con `--viejo` |
