# Dibujar con `secuencia.py`

El script de cada diagrama va en la carpeta de trabajo, no en la skill:

```python
import sys
sys.path.insert(0, '<carpeta de esta skill>/scripts')
from secuencia import Secuencia

d = Secuencia('Registrar Devolución', 'diagrama-clases-instituto.resumen.json')
d.actor('Encargado')
d.objeto('cp', 'ControladorPrestamos')
d.objeto('in', 'Instituto')
d.objeto('ca', 'Catalogo')
with d.mensaje('cp', 'registrarDevolucion(dni, codigo, condicion, obs, cargo)'):
    with d.mensaje('in', 'buscarRecurso(codigo)', devuelve='recurso'):
        d.mensaje('ca', 'buscar(codigo)', devuelve='recurso')
d.guardar('diagrama-secuencia-registrar-devolucion.png')
```

Necesita Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Si el navegador está en una carpeta poco común, indicarla en la variable de entorno `CHROME`.

**Quién envía no se escribe.** Lo que va dentro de un `with` lo envía el objeto que recibió ese mensaje. Afuera de todos, lo envía el actor.

**Los números y las vueltas tampoco:** el script numera, y dibuja cada retorno según lo que devuelve el método en el diagrama de clases.

- `Secuencia(caso, clases, idioma='es')`: `clases` es el `.resumen.json` del diagrama de clases.
- `actor(nombre, tipo='persona'|'sistema')`: `sistema` para el Reloj y lo que no es una persona.
- `objeto(id, clase, nombre='')`: también los que se crean después.
- `mensaje(id, texto, si=None, por_cada=None, devuelve=None, asincrono=False)`: `si='hay atraso'` es la condición, y `por_cada='socio en socios'`, la repetición: dibuja un marco `loop [hay más socios]` alrededor. Si no se recorre una colección, la condición tal cual: `por_cada='quedan intentos'`. El script agrega los corchetes.
- El texto va igual que en el diagrama de clases, sin los tipos: `'registrarDevolucion(fecha, cond, obs, tarifa)'`. Si el nombre, un parámetro o el orden cambian, avisa.
- `devuelve='socio'`: el nombre del objeto o de la colección que recibe quien envía, para que pueda hablarle después. No se dibuja: el retorno muestra la clase. Con un dato no hace falta, y si el método no devuelve nada, no va: la respuesta es `ok`.
- `asincrono=True`: quien envía sigue sin esperar la respuesta. No lleva `devuelve`.
- `crea(id, 'create(motivo, monto)', si=None, por_cada=None)`: el retorno es la clase del objeto.
- `with d.por_cada('socio en socios'):` pone en un mismo `loop` varios mensajes que se repiten.
- `with d.alt():` con un `with d.rama('condición'):` por cada camino:

  ```python
  with d.alt():
      with d.rama('con daño o faltantes'):
          d.mensaje('re', 'enviarAMantenimiento()')
      with d.rama('en buen estado'):
          d.mensaje('re', 'liberar(hoy)', devuelve='reserva')
  ```

  Un objeto que se crea u obtiene en una sola rama no se puede usar después del `alt`: en la otra no existe.
- `with d.incluye('Notificar al Socio'):` y `with d.extiende('Registrar Cargo por Daño'):` marcan los mensajes de ese caso. Si está repartido entre dos objetos y los mensajes son seguidos, repetirlo: queda una sola llave.
- `guardar(ruta)` va al final, con un diagrama por script. Si hay avisos, deja la imagen igual y termina con código 1.

## Nombres

El nombre del objeto es el mismo de `devuelve`: con `d.mensaje('in', 'buscarSocio(dni)', devuelve='socio')`, el objeto es `objeto('so', 'Socio', 'socio')`. Así el script sabe que quien envió ese mensaje ya lo conoce. En una repetición vale lo mismo: `socio en socios` trae a `socio`.

El mensaje a un objeto de una subclase se controla con lo que hereda. Si el comportamiento depende de la subclase, usar la clase base: el mensaje es el mismo, y eso es el Polimorfismo. La excepción son los estados del patrón State, que van con su subclase.

## Disposición

Las posiciones se calculan solas. Lo que se elige es el orden de `objeto`: el controlador primero, y los demás a medida que aparecen, para que los mensajes vayan de izquierda a derecha. Los servicios y adaptadores, al final. Si queda muy ancho, acercar los que más se hablan.

## Variantes

- **En inglés:** `idioma='en'`, con los nombres del diagrama de clases en inglés. La repetición es `customer in customers`, y se dibuja `[more customers]`.
- **Según un lenguaje:** nada que indicar. Los nombres salen del diagrama de clases, que ya sigue sus convenciones.

Ejemplo completo: `scripts/ejemplo_base.py`.
