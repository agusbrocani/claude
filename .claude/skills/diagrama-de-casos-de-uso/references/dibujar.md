# Dibujar con `casos_de_uso.py`

El script de cada diagrama va en la carpeta de trabajo, no en la skill, y empieza así:

```python
import sys
sys.path.insert(0, '<carpeta de esta skill>/scripts')
from casos_de_uso import CasosDeUso
```

Necesita Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Si el navegador está en una carpeta poco común, indicarla en la variable de entorno `CHROME`.

- `CasosDeUso(ancho, alto, idioma='es')`. Con `'en'` cambian las referencias; los nombres se pasan ya traducidos.
- `limite(x, y, w, h, nombre)`: el rectángulo del sistema.
- `actor(id, x, y, nombre, tipo='persona'|'sistema', rol='principal'|'apoyo')`.
- `caso(id, x, y, nombre, subfuncion=False, puntos=[...])`. El nombre acepta un salto de línea.
- `comunica(actor, caso1, caso2...)`, `incluye(base, incluido)`, `extiende(extension, base, punto, condicion)`.
- `referencias(x, y)`: abajo, fuera del límite. Ocupan unos 1450 de ancho.
- Los textos de las flechas se ubican solos.

Disposición que funciona: casos de objetivo de usuario en una columna, cada 105 de alto, agrupados junto a su actor. Los de subfunción en una segunda columna, 500 o más a la derecha. 

Si una línea cruza un caso, probar en este orden:

1. Agrupar los casos de cada actor, con los compartidos en el medio, y poner al actor a la altura promedio de los suyos. Un actor llega bien a cuatro o cinco casos seguidos.
2. Mover los de subfunción: conviene que queden a una altura cercana a los que los usan.
3. Un caso que inicia un actor y que además otros incluyen va en la segunda columna, a una altura en que la línea del actor pase libre, por ejemplo arriba o abajo de todos.
4. Agrandar el alto del lienzo y del límite: con más de ocho casos en la columna hace falta.

`guardar` va al final, con un diagrama por script: si hay avisos, deja la imagen igual y termina con código 1.

Ejemplo completo: `scripts/ejemplo_base.py`.
