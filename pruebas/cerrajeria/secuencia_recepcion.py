"""Registrar Recepcion de Orden de Compra: el estado es una enumeracion, y lo cambia la misma orden."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-secuencia/scripts'))
from secuencia import Secuencia

d = Secuencia('Registrar Recepción de Orden de Compra', sys.argv[2] if len(sys.argv) > 2 else 'clases.resumen.json')
d.actor('Vendedor')
d.objeto('co', 'ControladorOrdenes')
d.objeto('ce', 'Cerrajeria')
d.objeto('oc', 'OrdenDeCompra', 'orden')
d.objeto('lo', 'LineaDeOrden', 'linea')
d.objeto('ar', 'Articulo', 'articulo')
with d.mensaje('co', 'registrarRecepcionDeOrdenDeCompra(nro, cantidades)'):
    d.mensaje('ce', 'buscarOrden(nro)', devuelve='orden')
    with d.mensaje('oc', 'registrarRecepcion(cantidades)'):
        with d.mensaje('lo', 'recibir(cantidad)', por_cada='hay más lineas que llegaron'):
            d.mensaje('ar', 'reponerStock(cantidad)')
        with d.mensaje('oc', 'faltaRecibir()'):
            d.mensaje('lo', 'pendiente()', por_cada='linea en lineas')
with d.mensaje('co', 'cerrarOrden(nro)', si='no se espera lo que falta'):
    d.mensaje('ce', 'buscarOrden(nro)', devuelve='orden')
    d.mensaje('oc', 'cerrar()')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'secuencia-recepcion.png')
