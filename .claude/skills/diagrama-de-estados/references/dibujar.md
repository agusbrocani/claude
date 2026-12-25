# Dibujar con `estados.py`

El script de cada diagrama va en la carpeta de trabajo, no en la skill:

```python
import sys
sys.path.insert(0, '<carpeta de esta skill>/scripts')
from estados import Estados

d = Estados(900, 420, 'Reserva', clases='diagrama-clases-instituto.resumen.json')
d.inicio('I', 45, 185)
d.compuesto('AC', 100, 90, 690, 150, 'Activa')
d.estado('PE', 130, 160, 'Pendiente')
d.estado('DI', 550, 160, 'DisponibleParaRetirar')
d.estado('CA', 385, 335, 'Cancelada')
d.transicion('I', 'PE')
d.transicion('PE', 'DI', 'habilitarRetiro(limite)', accion='fechaLimite = limite')
d.transicion('AC', 'CA', 'cancelar()')
d.guardar('diagrama-estados-reserva.png')
```

Necesita Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Si el navegador está en una carpeta poco común, indicarla en la variable de entorno `CHROME`.

- `Estados(ancho, alto, sujeto, de='objeto', clases=None, idioma='es')`: `sujeto` es la clase. Para un caso de uso, su nombre exacto y `de='caso'`. `clases` es el `.resumen.json` del diagrama de clases. Se omite sólo si el sistema no tiene.
- `inicio(id, x, y)` y `fin(id, x, y)`: `x, y` es el centro.
- `estado(id, x, y, nombre)`: `x, y` es la esquina de arriba a la izquierda. Mide 50 de alto, y el ancho se calcula solo, desde 120.
- `compuesto(id, x, y, ancho, alto, nombre)`: contiene a los estados que se ubiquen adentro. Con State, lleva el nombre de la subclase abstracta. Dejar 70 arriba, por el nombre y los textos, y 30 en los otros lados.
- `transicion(a, b, evento, si=None, accion=None, camino=None)`: `si` es la condición. El script agrega los corchetes y la barra, y parte el texto si es largo. Controla cada `metodo(parametros)`, también en la condición y la acción. Varias acciones, separadas con coma.
- `izq`, `der`, `arriba`, `abajo`, `centro` y `medio` devuelven posiciones de un estado ya puesto.
- `guardar(ruta)` va al final, con un diagrama por script. Si hay avisos, deja la imagen igual y termina con código 1.

## Caminos

- **Enfrentados:** sin `camino`, sale una línea recta.
- **Con codos:** `camino=[('der', 175), (830, None), ('izq', 125)]`. Los extremos usan `('der'|'izq', y)` o `('arriba'|'abajo', x)`, y los puntos del medio, `(x, y)`, con `None` para no cambiar esa coordenada.
- **Ida y vuelta entre los mismos:** dos líneas paralelas, separadas 20 en la altura de un estado, con un texto arriba y el otro abajo.
- **A sí mismo:** sólo el lado, `camino='arriba'`. Uno por lado. En un compuesto, `transicion('AC', 'AC', evento)`, sin camino: el texto va adentro, un renglón por evento, arriba a la izquierda. Dejarle ese lugar.
- **De un compuesto a uno de los de adentro:** vale en todos. Desde el borde hacia él, `[('abajo', 200), ('abajo', 200)]`.
- **Texto pisado:** `lado='abajo'` o `lado='izq'` lo pasa al otro lado de la línea. `en=(x, y, 'middle')` lo fija a mano.

## Disposición

El recorrido habitual, de izquierda a derecha. Lo que lo interrumpe, como cancelar o vencer, abajo o en otra fila. Entre dos estados, el ancho del texto más 40. Arriba, los primeros 60 son del título.

## Variantes

- **En inglés:** `idioma='en'`, con los nombres del diagrama de clases en inglés. Los eventos de tiempo son `after 48 hours` y `when today > dueDate`.
- **Según un lenguaje:** nada que indicar. Los nombres salen del diagrama de clases, que ya sigue sus convenciones.

Ejemplos completos: `scripts/ejemplo_base.py` y `scripts/ejemplos_cerrajeria.py`.
