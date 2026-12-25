"""Trabajos y ordenes de compra de una cerrajeria, como estan en el codigo: el estado de Trabajo, con el patron State; el de OrdenDeCompra, con una enumeracion."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-clases/scripts'))
from uml import Diagrama

E, FAB = ': EstadoTrabajo', 'fabricacion'
CAMBIAN = ['dejarPendiente', 'empezar', 'terminar', 'entregar', 'deshacerEntrega', 'cancelar']
OTRAS = ['+ modificar(trabajo, datos, usos)', '+ cobrar(trabajo, pagos)']
redefine = lambda *ms: [f'+ {m}(trabajo){E}' for m in ms] + OTRAS

d = Diagrama(2540, 1330)
d.clase('CT', 40, 90, 'ControladorTrabajos', [], ['+ registrarTrabajo(datos, sena, usuarioId): Trabajo', '+ modificarTrabajo(id, datos, usuarioId)', '+ cancelarTrabajo(id, usuarioId): Dinero', '+ registrarPago(id, cobro, usuarioId): Dinero [0..1]'], 'controlador', ancho=410)
d.clase('RT', 600, 90, 'RepositorioTrabajos', [], ['+ buscar(id): Trabajo', '+ usosDe(productos): UsoDeProducto [0..*]', '+ validarResponsable(id)', '+ agregar(trabajo, usuarioId): Entero', '+ guardar(id, trabajo, usuarioId)'], FAB, ancho=360)
d.clase('CO', 1080, 90, 'ControladorOrdenes', [], ['+ registrarOrden(proveedorId, cantidades, usuarioId): Entero', '+ modificarOrden(id, cantidades, usuarioId)', '+ cancelarOrden(id, usuarioId)', '+ registrarRecepcionDeOrdenDeCompra(id, cantidades, cerrar, confirmarExceso, usuarioId): OrdenDeCompra'], 'controlador')
d.clase('RO', 2030, 90, 'RepositorioOrdenes', [], ['+ buscar(id): OrdenDeCompra', '+ nombreDelProveedor(id): Texto', '+ lineasDe(proveedorId, cantidades): LineaDeOrden [0..*]', '+ agregar(orden, usuarioId): Entero', '+ guardar(id, orden)'], FAB)
d.clase('TR', 600, 370, 'Trabajo', [], [f'+ {m}()' for m in CAMBIAN[:-1]] + ['+ cancelar(): Dinero', '+ modificar(datos, usos)', '+ cobrar(pagos)', '+ pasarA(destino)', '+ totalPagado(): Dinero', '+ saldo(): Dinero [0..1]', '+ cambiarDatos(datos, usos)', '+ agregarPagos(pagos)', '+ devolverPagos()', '+ descontarProductos()', '+ reponerProductos()'], ancho=360)
d.clase('ET', 40, 420, 'EstadoTrabajo', [], redefine(*CAMBIAN) + ['{ si no se redefine, lo rechaza }'], abstracta=True, ancho=380)
d.clase('SE', 40, 860, 'SinEntregar', [], redefine('dejarPendiente', 'empezar', 'terminar', 'entregar', 'cancelar'), abstracta=True, ancho=380)
d.clase('EN', 460, 860, 'Entregado', [], redefine('deshacerEntrega', 'cancelar'), ancho=380)
d.clase('CA', 880, 860, 'Cancelado')
d.clase('PE', 40, 1180, 'Pendiente')
d.clase('EC', 260, 1180, 'EnCurso')
d.clase('LI', 480, 1180, 'Listo')
d.clase('UP', 1110, 400, 'UsoDeProducto', ['+ cantidad: Entero'], ['+ descontar()', '+ reponer()'], ancho=230)
d.clase('PG', 1110, 570, 'Pago', ['+ medio: Texto', '+ monto: Dinero'], ancho=230)
d.clase('DT', 1110, 860, 'DatosTrabajo', ['+ tipo: Texto', '+ responsable_id: Entero [0..1]', '+ descripcion: Texto', '+ cliente: Texto', '+ telefono: Texto', '+ direccion: Texto', '+ dia: Fecha [0..1]', '+ hora: Hora [0..1]', '+ presupuesto: Dinero [0..1]'], ancho=280)
d.clase('AR', 1490, 400, 'Articulo', ['+ id: Entero', '+ nombre: Texto', '+ descuentaDe: Entero [0..1]'], ['+ descontarStock(cantidad)', '+ reponerStock(cantidad)'], ancho=270)
d.clase('OC', 2050, 370, 'OrdenDeCompra', ['+ proveedorId: Entero', '+ proveedor: Texto', '- estado: EstadoOrden'], ['+ modificar(cantidades, nuevas)', '+ registrarRecepcion(cantidades, confirmarExceso)', '+ cerrar()', '+ cancelar()', '+ faltaRecibir(): Booleano', '+ estaPendiente(): Booleano', '+ unidadesQueLlegan(cantidades): Entero'], ancho=400)
d.clase('LO', 2050, 790, 'LineaDeOrden', ['+ codigo: Texto', '- pedida: Entero', '- recibida: Entero', '+ costo: Dinero [0..1]'], ['+ pedir(cantidad)', '+ recibir(cantidad)', '+ pendiente(): Entero'], ancho=400)
d.enumeracion('E2', 1490, 860, 'EstadoOrden', ['PENDIENTE', 'RECIBIDA', 'CANCELADA'], ancho=270)

r = d.relacion
r('CT', 'RT', 'Consulta', '1', '1', [('der', 170), ('izq', 170)])
r('CO', 'RO', 'Consulta', '1', '1', [('der', 170), ('izq', 170)])
r('RT', 'TR', 'Guarda', '1', '0..*', [('abajo', 780), ('arriba', 780)])
r('RO', 'OC', 'Guarda', '1', '0..*', [('abajo', 2250), ('arriba', 2250)])
r('TR', 'ET', 'Está en', '1', '1', [('izq', 540), ('der', 540)], 'composicion')
r('TR', 'UP', 'Usa', '1', '0..*', [('der', 460), ('izq', 460)], 'composicion')
r('TR', 'PG', 'Se cobra con', '1', '0..*', [('der', 630), ('izq', 630)], 'composicion')
r('TR', 'DT', 'Se describe con', '1', '1', [('der', 740), ('arriba', 1250)], 'composicion')
r('UP', 'AR', 'Es de', '0..*', '1', [('der', 460), ('izq', 460)])
r('OC', 'LO', 'Contiene', '1', '1..*', [('abajo', 2250), ('arriba', 2250)], 'composicion')
r('LO', 'AR', 'Pide', '0..*', '1', [('izq', 840), (1625, None), ('abajo', 1625)])
d.herencia('ET', ['SE', 'EN', 'CA'])
d.herencia('SE', ['PE', 'EC', 'LI'])
d.referencias(2050, 1080)
d.verificar_casos(['Registrar Recepción de Orden de Compra', 'Registrar Pago'],
                  {'Gestionar Trabajo': ['registrarTrabajo', 'modificarTrabajo', 'cancelarTrabajo'],
                   'Gestionar Órdenes de Compra': ['registrarOrden', 'modificarOrden', 'cancelarOrden']})
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'clases.png')
