# Registrar Devolución

| **Nombre** | Registrar Devolución |
| --- | --- |
| **Tipo** | Base |
| **Descripción general** | El caso de uso inicia cuando el Encargado selecciona “Registrar Devolución”. El Encargado ingresa el DNI del socio, selecciona el préstamo, indica la condición de devolución si es una herramienta y confirma. Finaliza cuando el sistema registra la devolución y cierra el préstamo, con lo que el Encargado deja asentado que el recurso volvió y, si es una herramienta, en qué condición. |
| **Actor principal** | Encargado |
| **Actor secundario** | No aplica |
| **Autor** | Juan Pérez |
| **Fecha de creación** | 22/12/2026 |
| **Casos incluidos** | Asignar Recurso al Siguiente Socio |
| **Puntos de extensión** | Condición de devolución, paso 7 |

## Precondiciones

- Solicitar Préstamo: el socio tiene un préstamo activo

## Flujo normal

1. El **Encargado** **selecciona** *“Registrar Devolución”* e **inicia** el caso de uso.
2. El **sistema** **muestra** la interfaz con la fecha y el nombre del Encargado.
3. El **Encargado** **ingresa** el DNI del socio.
4. El **sistema** **muestra** el nombre del socio y **carga** sus préstamos activos.
5. El **Encargado** **selecciona** el préstamo.
6. El **sistema** **muestra** el recurso y la fecha de vencimiento, y **carga** las condiciones de devolución.
7. El **Encargado** **selecciona** la condición de devolución.

   *[Punto de extensión: Condición de devolución]*
8. El **sistema** **muestra** el resumen de la devolución.
9. El **Encargado** **oprime** *“Confirmar”*.
10. El **sistema** **muestra** el mensaje *“Devolución registrada”* y **finaliza** el caso de uso.

## Postcondiciones

- El Encargado dejó asentado que el recurso volvió y, si es una herramienta, en qué condición.
- La devolución quedó registrada con su fecha y el préstamo dejó de estar activo.
- Si hubo atraso, la multa quedó registrada.
- Si la herramienta volvió dañada, la observación quedó registrada.
- El recurso quedó disponible, reservado o en mantenimiento.
- Si había reservas pendientes, el recurso quedó asignado al siguiente socio y, salvo que fallara el envío, el socio quedó notificado por WhatsApp.

## Flujos alternativos

### A0: Cancelación

En cualquier momento antes del paso 9:

*.1) El **Encargado** **oprime** *“Cancelar”*.

*.2) El **sistema** **finaliza** el caso de uso.

### A1: DNI inexistente

4.1.1) El **sistema** **muestra** el mensaje *“El DNI no corresponde a ningún socio”* y continúa en el paso 3.

### A2: El socio no tiene préstamos activos

4.2.1) El **sistema** **muestra** el mensaje *“El socio no tiene recursos para devolver”* y continúa en el paso 3.

### A3: Préstamo vencido de una herramienta

6.1.1) El **sistema** **muestra** el recurso, los días de atraso y la multa, **carga** las condiciones de devolución y continúa en el paso 7.

### A4: El recurso es un libro

6.2.1) El **sistema** **muestra** el recurso, la fecha de vencimiento y, si está vencido, los días de atraso y la multa, sin condiciones de devolución, y continúa en el paso 9.

### A5: Herramienta dañada

8.1.1) El **sistema** **muestra** el mensaje *“Describa el daño”*.

8.1.2) El **Encargado** **ingresa** la observación.

8.1.3) El **sistema** **muestra** el resumen con la observación y continúa en el paso 9.

### A6: Herramienta dañada o incompleta

10.1.1) El **sistema** **muestra** el mensaje *“Devolución registrada. La herramienta quedó en mantenimiento”* y **finaliza** el caso de uso.

### A7: Libro o herramienta en buen estado, con reservas pendientes

10.2.1) El **sistema** **muestra** el mensaje *“Devolución registrada. El recurso quedó reservado”* y **finaliza** el caso de uso.

*[Se incluye Asignar Recurso al Siguiente Socio]*

### A8: Libro o herramienta en buen estado, con reservas pendientes, y falla el aviso por WhatsApp

10.3.1) El **sistema** **muestra** el mensaje *“Devolución registrada. El recurso quedó reservado, pero no se pudo avisar al socio”* y **finaliza** el caso de uso.

*[Se incluye Asignar Recurso al Siguiente Socio]*
