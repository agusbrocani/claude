---
name: patrones-grasp
description: Asigna las responsabilidades de un sistema a sus clases y justifica cada una con los patrones GRASP. Usar siempre que haya que diseñar o modelar un sistema en clases, también antes de dibujar un diagrama de clases, resolver un parcial o ejercicio de diseño, decidir qué clase se ocupa de algo, explicar un patrón GRASP, o revisar si un diseño o un código está bien repartido, aunque no se nombre GRASP. No dibuja diagramas.
---

# Patrones GRASP

Todo diseño se justifica con GRASP: cada responsabilidad tiene una clase, y un motivo para estar ahí.

## Pasos

1. **Leer el enunciado o el código completo.** Anotar conceptos (clases), reglas (responsabilidades) y lo que no aclara (supuestos).
2. **Listar las responsabilidades:** qué hay que saber, qué hay que hacer y qué eventos llegan de afuera. Si hay casos de uso, cada uno es un evento.
3. **Asignar cada una con GRASP**, con la tabla de abajo.
4. **Revisar:** ninguna responsabilidad sin dueño, ninguna clase que haga todo, ninguna sin comportamiento ni datos propios. Si algo falla, volver al paso 3.
5. **Entregar.**

## Los patrones

| Pregunta | Patrón | Dónde va |
| --- | --- | --- |
| ¿Quién recibe el evento del sistema? | Controlador | `Controlador...`, uno por grupo de casos de uso. Coordina y delega; no valida ni calcula |
| ¿Quién tiene los datos para resolverlo? | Experto en Información | Esa clase del dominio |
| ¿Quién contiene, registra o tiene los datos para inicializarlo? | Creador | Ese lo crea. Suele ser el todo de una composición |
| ¿Cambia el comportamiento según el tipo? | Polimorfismo | Operación redefinida en las subclases, sin preguntar por el tipo |
| ¿Experto le bajaría la cohesión al dominio? | Fabricación Pura | Clase inventada, por ejemplo un servicio de notificaciones |
| ¿Dos partes no deberían conocerse? | Indirección | Un intermediario entre ellas |
| ¿Hay algo externo o que puede variar? | Variaciones Protegidas | Una interfaz estable por delante. Si es un sistema externo, un `Adaptador` con su nombre la implementa |

**Bajo Acoplamiento** y **Alta Cohesión** no asignan: sirven para elegir entre alternativas. Los de las últimas filas, sólo si el problema los pide.

- **Cambia un valor o cambia el comportamiento.** Si entre tipos cambia sólo un valor, como el precio por hora, es un dato, y se modifica sin tocar el código. Las subclases son para comportamiento o relaciones distintas.
- **Controlador saturado:** si recibe demasiados eventos, dividirlo. Si hace el trabajo, delegarlo.
- **Sin gestores**, salvo que se pidan: Larman no los usa. Si se piden, son Fabricaciones Puras que coordinan, y las reglas siguen en los expertos.
- **Un actor es una clase sólo si el sistema guarda datos de él.** Un Administrador que se da de alta lo es; el Reloj, no.
- **Un patrón GoF no reemplaza a GRASP:** si el diseño usa uno, también se justifica con estos principios.
- **Un servicio interno**, como un aviso dentro de la aplicación, no necesita interfaz ni adaptador.

## Entregar

Corto, con el resumen primero:

1. La idea central, en pocas frases.
2. Tabla de responsabilidad, clase, patrón y motivo.
3. Dónde chocan dos patrones y qué se priorizó, si pasa.
4. Supuestos sobre lo que el enunciado no aclara.

Si el pedido es una consulta o una revisión, responder sólo eso, con el mismo criterio de justificación.
