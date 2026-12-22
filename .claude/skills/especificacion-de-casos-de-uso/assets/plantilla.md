# [Nombre del caso de uso]

| **Nombre** | [Verbo + objetivo, igual que en el diagrama] |
| --- | --- |
| **Tipo** | [Base, Include o Extend] |
| **Descripción general** | [Resumen breve de cómo se desarrolla el caso de uso, desde que el actor lo inicia hasta que finaliza y obtiene el/los beneficio/s] |
| **Actor principal** | [Quien inicia el caso de uso, con el mismo nombre que en el diagrama] |
| **Actor secundario** | [Quien debe participar obligatoriamente para finalizar el caso de uso, o “No aplica”] |
| **Autor** | [Nombre y apellido de la persona que escribió el caso de uso] |
| **Fecha de creación** | [DD/MM/AAAA] |
| **Casos incluidos** | [Mismo nombre que en el diagrama de casos de uso, o “No tiene”] |
| **Puntos de extensión** | [Misma etiqueta que en el diagrama de casos de uso, paso N, o “No tiene”] |

## Precondiciones

- [Caso de uso inmediato anterior, con el mismo nombre que en el diagrama]: [estado que deja y que este caso necesita]. Uno por renglón, o “No tiene”

## Flujo normal

1. El **[Nombre del actor]** **[verbo]** *“[Nombre del caso de uso]”* e **inicia** el caso de uso.
2. El **sistema** **[verbo]** [respuesta inicial].

   *[Se incluye comunicación con [sistema externo], a los efectos de obtener [dato]]*
3. El **[Nombre del actor]** **[verbo]** [dato u opción].

   *[Punto de extensión: etiqueta del diagrama]*
4. El **sistema** **[verbo]** [respuesta].
5. **Para cada** [elemento]:

   5.1) El **[Nombre del actor]** **[verbo]** [dato u opción].

   5.2) El **sistema** **[verbo]** [respuesta].
6. El **[Nombre del actor]** **[verbo]** *“[Confirmación]”*.
7. El **sistema** **[verbo]** [resultado] y **finaliza** el caso de uso.

   *[Se incluye Nombre del caso incluido]*

## Postcondiciones

- [Beneficio/s que obtuvo el actor al realizar el caso de uso]
- [Registros, notificaciones y demás cambios que quedaron hechos una vez concretado]

## Flujos alternativos

### A0: Cancelación

En cualquier momento antes del paso 6:

*.1) El **[Nombre del actor]** **[verbo]** *“Cancelar”*.

*.2) El **sistema** **finaliza** el caso de uso.

### A1: [Situación detectada en el paso 4]

4.1.1) El **sistema** **muestra** el mensaje *“[Texto]”* y continúa en el paso 3.

### A2: [Otra situación en el mismo paso 4]

4.2.1) El **sistema** **muestra** el mensaje *“[Texto]”* y **finaliza** el caso de uso.

### A3: [Situación detectada dentro del Para cada, en el paso 5.2]

5.2.1.1) El **sistema** **muestra** el mensaje *“[Texto]”* y continúa en el paso 5.1.

### A4: [Restricción o falla que hay que contemplar en el paso 7]

7.1.1) El **sistema** **muestra** el mensaje *“[Texto]”* y **finaliza** el caso de uso.
