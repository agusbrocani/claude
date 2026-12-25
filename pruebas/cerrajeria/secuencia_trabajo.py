"""Gestionar Trabajo: Trabajo le delega a su estado, y guarda el que le devuelve."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-secuencia/scripts'))
from secuencia import Secuencia

d = Secuencia('Gestionar Trabajo', sys.argv[2] if len(sys.argv) > 2 else 'clases.resumen.json')
d.actor('Vendedor')
d.objeto('ct', 'ControladorTrabajos')
d.objeto('ce', 'Cerrajeria')
d.objeto('tr', 'Trabajo', 'trabajo')
d.objeto('us', 'UsoDeProducto', 'uso')
d.objeto('ar', 'Articulo', 'articulo')
d.objeto('pe', 'Pendiente', 'pendiente')
d.objeto('ec', 'EnCurso', 'enCurso')
d.objeto('li', 'Listo', 'listo')
d.objeto('en', 'Entregado', 'entregado')
d.objeto('ca', 'Cancelado', 'cancelado')
d.objeto('pg', 'Pago', 'devolucion')

with d.mensaje('ct', 'registrarTrabajo(datos)'):
    with d.mensaje('ce', 'registrarTrabajo(datos)', devuelve='trabajo'):
        with d.crea('tr', 'create(descripcion, cliente, presupuesto)'):
            d.crea('us', 'create(articulo, cantidad)', por_cada='hay más productos que se usan')
            d.crea('pe')
for evento, estado, siguiente in (('empezar', 'pe', 'ec'), ('terminar', 'ec', 'li')):
    with d.mensaje('ct', f'{evento}Trabajo(nro)'):
        d.mensaje('ce', 'buscarTrabajo(nro)', devuelve='trabajo')
        with d.mensaje('tr', f'{evento}()'):
            with d.mensaje(estado, f'{evento}(trabajo)'):
                d.crea(siguiente)
with d.mensaje('ct', 'entregarTrabajo(nro)'):
    d.mensaje('ce', 'buscarTrabajo(nro)', devuelve='trabajo')
    with d.mensaje('tr', 'entregar()'):
        with d.mensaje('li', 'entregar(trabajo)'):
            with d.mensaje('tr', 'descontarProductos()'):
                with d.mensaje('us', 'descontar()', por_cada='uso en usos'):
                    d.mensaje('ar', 'descontarStock(cantidad)')
            d.crea('en')
with d.mensaje('ct', 'cancelarTrabajo(nro)'):
    d.mensaje('ce', 'buscarTrabajo(nro)', devuelve='trabajo')
    with d.mensaje('tr', 'cancelar()'):
        d.mensaje('tr', 'totalPagado()')
        with d.mensaje('en', 'cancelar(trabajo)'):
            with d.mensaje('tr', 'devolverPagos()'):
                d.crea('pg', 'create(fecha, medio, monto)', por_cada='hay más medios con los que se pagó')
            with d.mensaje('tr', 'reponerProductos()'):
                with d.mensaje('us', 'reponer()', por_cada='uso en usos'):
                    d.mensaje('ar', 'reponerStock(cantidad)')
            d.crea('ca')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'secuencia-trabajo.png')
