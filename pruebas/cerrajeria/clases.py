"""Trabajos y ordenes de compra de una cerrajeria: el estado de Trabajo, con el patron State; el de OrdenDeCompra, con una enumeracion."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-clases/scripts'))
from uml import Diagrama

d = Diagrama(2090, 1110)
d.clase('CT', 40, 90, 'ControladorTrabajos', [], ['+ registrarTrabajo(datos): Trabajo', '+ empezarTrabajo(nro)', '+ terminarTrabajo(nro)', '+ entregarTrabajo(nro)', '+ cancelarTrabajo(nro): Dinero'], 'controlador', ancho=330)
d.clase('CE', 490, 90, 'Cerrajeria', [], ['+ registrarTrabajo(datos): Trabajo', '+ buscarTrabajo(nro): Trabajo [0..1]', '+ registrarOrden(datos): OrdenDeCompra', '+ buscarOrden(nro): OrdenDeCompra [0..1]'], ancho=350)
d.clase('CO', 960, 90, 'ControladorOrdenes', [], ['+ registrarOrden(datos): OrdenDeCompra', '+ modificarOrden(nro, lineas)', '+ cancelarOrden(nro)', '+ registrarRecepcionDeOrdenDeCompra(nro, cantidades)', '+ cerrarOrden(nro)'], 'controlador', ancho=460)
d.clase('TR', 490, 370, 'Trabajo', ['- descripcion: Texto', '- cliente: Texto', '- presupuesto: Dinero [0..1]'], ['+ empezar()', '+ terminar()', '+ entregar()', '+ cancelar(): Dinero', '+ totalPagado(): Dinero', '+ descontarProductos()', '+ reponerProductos()', '+ devolverPagos()'], ancho=350)
R = ': EstadoTrabajo'
d.clase('ET', 40, 400, 'EstadoTrabajo', [], ['+ empezar(trabajo)' + R, '+ terminar(trabajo)' + R, '+ entregar(trabajo)' + R, '+ cancelar(trabajo)' + R, '{ si no se redefine, lo rechaza }'], abstracta=True, ancho=310)
d.clase('SE', 40, 760, 'SinEntregar', [], ['+ entregar(trabajo)' + R, '+ cancelar(trabajo)' + R], abstracta=True, ancho=310)
d.clase('EN', 390, 760, 'Entregado', [], ['+ cancelar(trabajo)' + R], ancho=290)
d.clase('CA', 720, 760, 'Cancelado')
d.clase('PE', 40, 960, 'Pendiente', [], ['+ empezar(trabajo)' + R], ancho=290)
d.clase('EC', 360, 960, 'EnCurso', [], ['+ terminar(trabajo)' + R], ancho=290)
d.clase('LI', 680, 960, 'Listo')
d.clase('UP', 990, 400, 'UsoDeProducto', ['- cantidad: Entero'], ['+ descontar()', '+ reponer()'], ancho=220)
d.clase('PG', 990, 590, 'Pago', ['- fecha: Fecha', '- medio: MedioDePago', '- monto: Dinero'], ancho=220)
d.clase('AR', 1330, 400, 'Articulo', ['- nombre: Texto', '- stock: Entero'], ['+ descontarStock(cantidad)', '+ reponerStock(cantidad)'], ancho=260)
d.clase('OC', 1720, 370, 'OrdenDeCompra', ['- fecha: Fecha', '- estado: EstadoOrden'], ['+ modificar(lineas)', '+ registrarRecepcion(cantidades)', '+ faltaRecibir(): Booleano', '+ cerrar()', '+ cancelar()'], ancho=320)
d.clase('LO', 1720, 700, 'LineaDeOrden', ['- pedida: Entero', '- recibida: Entero', '- costo: Dinero'], ['+ recibir(cantidad)', '+ pendiente(): Entero'], ancho=320)
d.enumeracion('E1', 990, 850, 'MedioDePago', ['Efectivo', 'Transferencia', 'Tarjeta'], ancho=220)
d.enumeracion('E2', 1330, 850, 'EstadoOrden', ['PENDIENTE', 'RECIBIDA', 'CANCELADA'], ancho=260)

r = d.relacion
r('CT', 'CE', 'Consulta', '1', '1', [('der', 170), ('izq', 170)])
r('CO', 'CE', 'Consulta', '1', '1', [('izq', 170), ('der', 170)])
r('CE', 'TR', 'Registra', '1', '0..*', [('abajo', 665), ('arriba', 665)], 'composicion')
r('CE', 'OC', 'Registra', '1', '0..*', [('abajo', 780), (None, 310), ('arriba', 1880)], 'composicion')
r('TR', 'ET', 'Está en', '1', '1', [('izq', 470), ('der', 470)], 'composicion')
r('TR', 'UP', 'Usa', '1', '0..*', [('der', 460), ('izq', 460)], 'composicion')
r('TR', 'PG', 'Se cobra con', '1', '0..*', [('der', 640), ('izq', 640)], 'composicion')
r('UP', 'AR', 'Es de', '0..*', '1', [('der', 460), ('izq', 460)])
r('OC', 'LO', 'Contiene', '1', '1..*', [('abajo', 1880), ('arriba', 1880)], 'composicion')
r('LO', 'AR', 'Pide', '0..*', '1', [('izq', 780), ('abajo', 1460)])
d.herencia('ET', ['SE', 'EN', 'CA'], y_barra=715)
d.herencia('SE', ['PE', 'EC', 'LI'])
d.referencias(1740, 890)
d.verificar_casos(['Registrar Recepción de Orden de Compra'],
                  {'Gestionar Trabajo': ['registrarTrabajo', 'empezarTrabajo', 'terminarTrabajo', 'entregarTrabajo', 'cancelarTrabajo'],
                   'Gestionar Órdenes de Compra': ['registrarOrden', 'modificarOrden', 'cancelarOrden']},
                  {'Registrar Recepción de Orden de Compra': ['cerrarOrden']})
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'clases.png')
