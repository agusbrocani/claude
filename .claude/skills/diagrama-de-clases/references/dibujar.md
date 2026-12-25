# Dibujar con `uml.py`

El script de cada diagrama va en la carpeta de trabajo, no en la skill, y empieza así:

```python
import sys
sys.path.insert(0, '<carpeta de esta skill>/scripts')
from uml import Diagrama
```

Necesita Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Si el navegador está en una carpeta poco común, indicarla en la variable de entorno `CHROME`.

- Lienzo de referencia: 2270 × 1660 para unas 20 clases. Achicarlo si hay menos.
- Disposición: controladores arriba, raíz y catálogo debajo, entidades al medio, subclases debajo de su clase base, servicios e interfaces a la derecha, enumeraciones a un costado.
- `clase(id, x, y, nombre, atributos, metodos, rol)` calcula el ancho sola. También hay `interfaz` y `enumeracion`.
- `relacion(a, b, nombre, card_a, card_b, camino, tipo)`: `a` es el todo en composición y agregación. El camino usa `('der'|'izq', y)` y `('arriba'|'abajo', x)` en los extremos, y puntos `(x, y)` en los codos.
- Dejar 110 o más de separación donde vaya un nombre de relación en horizontal.
- `clase(..., abstracta=True, metodos_abstractos=[...])` pone la cursiva, y `de_clase=[...]` subraya los miembros `static`. `activa=True` es para la que corre en su propio hilo. Los textos se pasan igual que en la lista de miembros.
- Si dos líneas se cruzan, probar primero cambiar de lugar las clases, y después el lado por el que sale la línea.
- `izq`, `der`, `arriba`, `abajo` y `centro` devuelven posiciones de una clase ya puesta.
- `herencia(padre, [hijas])` e `implementa(clase, interfaz)` ponen el triángulo. Si varias clases implementan la misma interfaz, `implementa([clases], interfaz)`: van debajo, una al lado de la otra.
- `verificar_casos(casos, gestionar, pasos)`: sólo si hay DCU, antes de `guardar`. `casos` son los nombres tal cual figuran en el DCU, sin los de subfunción; `gestionar` es `{'Gestionar Socios': ['registrarAlumno', ...]}`, y `pasos`, los demás métodos que necesita algún paso de un caso: `{'Responder Presupuesto': ['consultarPresupuesto']}`.
- Si un nombre queda pisado, usar `nombre_en=(x, y, 'start')` o `lado='izq'`.

`guardar` va al final, con un diagrama por script: si hay avisos, deja la imagen igual y termina con código 1.

Ejemplo completo: `scripts/ejemplo_base.py`.
