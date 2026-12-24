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
    with d.mensaje('in', 'recurso := buscarRecurso(codigo)'):
        d.mensaje('ca', 'recurso := buscar(codigo)')
d.guardar('diagrama-secuencia-registrar-devolucion.png')
```

Necesita Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Si el navegador está en una carpeta poco común, indicarla en la variable de entorno `CHROME`.

**Quién envía no se escribe.** Lo que va dentro de un `with` lo envía el objeto que recibió ese mensaje. Afuera de todos, lo envía el actor.

- `Secuencia(caso, clases, idioma='es')`: `clases` es el `.resumen.json` del diagrama de clases.
- `actor(nombre, tipo='persona'|'sistema')`: `sistema` para el Reloj y lo que no es una persona.
- `objeto(id, clase, nombre='')`: también los que se crean después. El color sale del diagrama de clases.
- `mensaje(id, texto, si=None, por_cada=None)`: `si='dias > 0'` es la condición, y `por_cada='socio en socios'`, la iteración. El script agrega los corchetes.
- `crea(id, 'create(fecha, monto)', si=None, por_cada=None)`.
- `with d.por_cada('socio en socios'):` recuadra varios mensajes que se repiten.
- `with d.incluye('Notificar al Socio'):` y `with d.extiende('Registrar Cargo por Daño'):` marcan los mensajes de ese caso. Si está repartido entre dos objetos y los mensajes son seguidos, repetirlo: queda una sola llave.
- `guardar(ruta)` va al final, con un diagrama por script. Si hay avisos, deja la imagen igual y termina con código 1.

## Nombres

El nombre del objeto es el del retorno que lo trae: con `socio := buscarSocio(dni)`, el objeto es `objeto('so', 'Socio', 'socio')`. Así el script sabe que quien envió ese mensaje ya lo conoce. En una iteración vale lo mismo: `socio en socios` trae a `socio`.

El mensaje a un objeto de una subclase se controla con lo que hereda. Si el comportamiento depende de la subclase, usar la clase base: el mensaje es el mismo, y eso es el Polimorfismo.

## Disposición

Las posiciones se calculan solas. Lo que se elige es el orden de `objeto`: el controlador primero, y los demás a medida que aparecen, para que los mensajes vayan de izquierda a derecha. Los servicios y adaptadores, al final. Si queda muy ancho, acercar los que más se hablan.

## Variantes

- **En inglés:** `idioma='en'`, con los nombres del diagrama de clases en inglés. La iteración es `customer in customers`.
- **Según un lenguaje:** nada que indicar. Los nombres salen del diagrama de clases, que ya sigue sus convenciones.

Ejemplo completo: `scripts/ejemplo_base.py`.
