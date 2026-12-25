"""Ejemplos de una aplicacion real: el estado con el patron State (Trabajo) y con una enumeracion (OrdenDeCompra).

Uso: python3 ejemplos_cerrajeria.py carpeta
"""
import sys
from pathlib import Path
from estados import Estados

CARPETA = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
CLASES = Path(__file__).resolve().parent.parent / 'assets' / 'ejemplo-clases-cerrajeria.json'


def trabajo():
    """Cada estado es una subclase de EstadoTrabajo, y el compuesto, la abstracta que agrupa a las que comparten metodos."""
    d = Estados(1310, 460, 'Trabajo', clases=CLASES)
    d.inicio('I', 45, 185)
    d.compuesto('SE', 100, 90, 690, 150, 'SinEntregar')
    d.estado('PE', 130, 160, 'Pendiente')
    d.estado('EC', 385, 160, 'EnCurso')
    d.estado('LI', 640, 160, 'Listo')
    d.estado('EN', 1110, 160, 'Entregado')
    d.estado('CA', 385, 370, 'Cancelado')
    d.fin('F', 200, 395)
    d.transicion('I', 'PE')
    d.transicion('PE', 'EC', 'empezar()')
    d.transicion('EC', 'LI', 'terminar()')
    d.transicion('SE', 'EN', 'entregar()', accion='descontarProductos()')
    d.transicion('SE', 'CA', 'cancelar()', accion='devolverPagos()')
    d.transicion('EN', 'CA', 'cancelar()', accion='devolverPagos(), reponerProductos()', camino=[('abajo', 1170), ('der', 395)])
    d.transicion('CA', 'F')
    d.guardar(CARPETA / 'ejemplo-trabajo.png')


def orden_de_compra():
    d = Estados(1130, 470, 'OrdenDeCompra', clases=CLASES)
    d.inicio('I', 45, 235)
    d.estado('PE', 250, 210, 'PENDIENTE', ancho=220)
    d.estado('RE', 840, 130, 'RECIBIDA')
    d.estado('CA', 840, 330, 'CANCELADA')
    d.fin('F', 1070, 255)
    d.transicion('I', 'PE')
    d.transicion('PE', 'PE', 'modificar(lineas)', camino='abajo')
    d.transicion('PE', 'PE', 'registrarRecepcion(cantidades)', si='faltaRecibir()', camino='arriba')
    d.transicion('PE', 'RE', 'registrarRecepcion(cantidades)', si='no faltaRecibir()', camino=[('der', 224), (520, None), ('izq', 145)])
    d.transicion('PE', 'RE', 'cerrar()', camino=[('der', 235), ('abajo', 900)])
    d.transicion('PE', 'CA', 'cancelar()', camino=[('der', 246), (520, None), ('izq', 355)])
    d.transicion('RE', 'F', camino=[('der', 155), ('arriba', 1070)])
    d.transicion('CA', 'F', camino=[('der', 355), ('abajo', 1070)])
    d.guardar(CARPETA / 'ejemplo-orden-de-compra.png')


trabajo()
orden_de_compra()
