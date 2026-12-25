"""Gestionar Trabajo: Trabajo le delega a su estado, y guarda el que le devuelve."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-secuencia/scripts'))
from secuencia import Secuencia

d = Secuencia('Gestionar Trabajo', sys.argv[2] if len(sys.argv) > 2 else 'clases.resumen.json')
d.actor('Vendedor')
d.objeto('ct', 'ControladorTrabajos')
d.objeto('rt', 'RepositorioTrabajos')
d.objeto('tr', 'Trabajo', 'trabajo')
d.objeto('us', 'UsoDeProducto', 'uso')
d.objeto('ar', 'Articulo', 'articulo')
d.objeto('pe', 'Pendiente', 'pendiente')
d.objeto('en', 'Entregado', 'entregado')
d.objeto('ca', 'Cancelado', 'cancelado')
d.objeto('pg', 'Pago', 'pago')

with d.mensaje('ct', 'registrarTrabajo(datos, sena, usuarioId)'):
    d.mensaje('rt', 'validarResponsable(id)')
    d.mensaje('rt', 'usosDe(productos)', devuelve='usos')
    with d.crea('tr', 'create(datos, usos)'):
        d.crea('pe')
    with d.mensaje('tr', 'cobrar(pagos)'):
        with d.mensaje('pe', 'cobrar(trabajo, pagos)'):
            d.mensaje('tr', 'agregarPagos(pagos)')
    d.mensaje('tr', 'pasarA(destino)')
    d.mensaje('rt', 'agregar(trabajo, usuarioId)')
with d.mensaje('ct', 'modificarTrabajo(id, datos, usuarioId)'):
    d.mensaje('rt', 'buscar(id)', devuelve='trabajo')
    d.mensaje('rt', 'validarResponsable(id)')
    d.mensaje('rt', 'usosDe(productos)', devuelve='usos')
    with d.mensaje('tr', 'modificar(datos, usos)'):
        with d.mensaje('pe', 'modificar(trabajo, datos, usos)'):
            d.mensaje('tr', 'cambiarDatos(datos, usos)')
    with d.mensaje('tr', 'pasarA(destino)'):
        with d.mensaje('tr', 'entregar()', si='destino es Entregado'):
            with d.mensaje('pe', 'entregar(trabajo)'):
                with d.mensaje('tr', 'descontarProductos()'):
                    with d.mensaje('us', 'descontar()', por_cada='uso en usos'):
                        d.mensaje('ar', 'descontarStock(cantidad)')
                d.crea('en')
    d.mensaje('rt', 'guardar(id, trabajo, usuarioId)')
with d.mensaje('ct', 'cancelarTrabajo(id, usuarioId)'):
    d.mensaje('rt', 'buscar(id)', devuelve='trabajo')
    with d.mensaje('tr', 'cancelar()'):
        d.mensaje('tr', 'totalPagado()')
        with d.mensaje('en', 'cancelar(trabajo)'):
            with d.mensaje('tr', 'devolverPagos()'):
                d.crea('pg', 'create(medio, monto)', por_cada='hay más medios con los que se pagó')
            with d.mensaje('tr', 'reponerProductos()'):
                with d.mensaje('us', 'reponer()', por_cada='uso en usos'):
                    d.mensaje('ar', 'reponerStock(cantidad)')
            d.crea('ca')
    d.mensaje('rt', 'guardar(id, trabajo, usuarioId)')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'secuencia-trabajo.png')
