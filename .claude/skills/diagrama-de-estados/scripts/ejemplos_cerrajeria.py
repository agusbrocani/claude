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
    d = Estados(1500, 590, 'Trabajo', clases=CLASES)
    d.inicio('I', 45, 255)
    d.compuesto('SE', 100, 90, 690, 280, 'SinEntregar')
    d.estado('PE', 130, 230, 'Pendiente')
    d.estado('EC', 385, 230, 'EnCurso')
    d.estado('LI', 640, 230, 'Listo')
    d.estado('EN', 1150, 230, 'Entregado')
    d.estado('CA', 385, 500, 'Cancelado')
    d.fin('F', 220, 525)
    d.transicion('I', 'PE')
    for k, evento in (('PE', 'dejarPendiente()'), ('EC', 'empezar()'), ('LI', 'terminar()')):      # desde el borde: vale en los tres
        d.transicion('SE', k, evento, camino=[('abajo', d.centro(k) - 20), ('abajo', d.centro(k) - 20)])
    d.transicion('SE', 'SE', 'modificar(datos, usos)')
    d.transicion('SE', 'SE', 'cobrar(pagos)')
    d.transicion('SE', 'EN', 'entregar()', accion='descontarProductos()', camino=[('der', 245), ('izq', 245)])
    d.transicion('EN', 'LI', 'deshacerEntrega()', accion='reponerProductos()', camino=[('izq', 265), ('der', 265)], lado='abajo')
    d.transicion('EN', 'EN', 'modificar(datos, usos)', accion='reponerProductos(), descontarProductos()', camino='arriba')
    d.transicion('EN', 'EN', 'cobrar(pagos)', camino='der')
    d.transicion('SE', 'CA', 'cancelar()', accion='devolverPagos()', camino=[('abajo', 485), ('arriba', 485)])
    d.transicion('EN', 'CA', 'cancelar()', accion='devolverPagos(), reponerProductos()', camino=[('abajo', 1210), ('der', 525)])
    d.transicion('CA', 'F')
    d.guardar(CARPETA / 'ejemplo-trabajo.png')


def orden_de_compra():
    d = Estados(1250, 470, 'OrdenDeCompra', clases=CLASES)
    d.inicio('I', 45, 235)
    d.estado('PE', 250, 210, 'PENDIENTE', ancho=220)
    d.estado('RE', 960, 130, 'RECIBIDA')
    d.estado('CA', 960, 330, 'CANCELADA')
    d.fin('F', 1190, 255)
    d.transicion('I', 'PE')
    d.transicion('PE', 'PE', 'modificar(cantidades, nuevas)', camino='abajo')
    d.transicion('PE', 'PE', 'registrarRecepcion(cantidades, confirmarExceso)', si='faltaRecibir()', camino='arriba')
    d.transicion('PE', 'RE', 'registrarRecepcion(cantidades, confirmarExceso)', si='no faltaRecibir()', camino=[('der', 224), (560, None), ('izq', 145)])
    d.transicion('PE', 'RE', 'cerrar()', camino=[('der', 235), ('abajo', 1020)])
    d.transicion('PE', 'CA', 'cancelar()', camino=[('der', 246), (560, None), ('izq', 355)])
    d.transicion('RE', 'F', camino=[('der', 155), ('arriba', 1190)])
    d.transicion('CA', 'F', camino=[('der', 355), ('abajo', 1190)])
    d.guardar(CARPETA / 'ejemplo-orden-de-compra.png')


trabajo()
orden_de_compra()
