"""Registrar Recepcion de Orden de Compra: el estado es una enumeracion, y lo cambia la misma orden."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-secuencia/scripts'))
from secuencia import Secuencia

d = Secuencia('Registrar Recepción de Orden de Compra', sys.argv[2] if len(sys.argv) > 2 else 'clases.resumen.json')
d.actor('Vendedor')
d.objeto('co', 'ControladorOrdenes')
d.objeto('ro', 'RepositorioOrdenes')
d.objeto('oc', 'OrdenDeCompra', 'orden')
d.objeto('lo', 'LineaDeOrden', 'linea')
d.objeto('ar', 'Articulo', 'articulo')
with d.mensaje('co', 'registrarRecepcionDeOrdenDeCompra(id, cantidades, cerrar, confirmarExceso, usuarioId)'):
    d.mensaje('ro', 'buscar(id)', devuelve='orden')
    d.mensaje('oc', 'unidadesQueLlegan(cantidades)')
    with d.mensaje('oc', 'registrarRecepcion(cantidades, confirmarExceso)'):
        d.mensaje('lo', 'pendiente()', por_cada='hay más lineas que llegaron')
        with d.mensaje('lo', 'recibir(cantidad)', por_cada='hay más lineas que llegaron'):
            d.mensaje('ar', 'reponerStock(cantidad)')
        with d.mensaje('oc', 'faltaRecibir()'):
            d.mensaje('lo', 'pendiente()', por_cada='linea en lineas')
    d.mensaje('oc', 'cerrar()', si='cerrar y estaPendiente()')
    d.mensaje('ro', 'guardar(id, orden)')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'secuencia-recepcion.png')
