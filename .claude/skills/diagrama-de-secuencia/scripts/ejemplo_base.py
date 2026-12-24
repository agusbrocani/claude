"""Diagrama de referencia: Registrar Devolucion, del Instituto de Jardineria."""
import sys
from pathlib import Path
from secuencia import Secuencia

CLASES = sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / 'assets' / 'ejemplo-clases.json'
d = Secuencia('Registrar Devolución', CLASES)
d.actor('Encargado')
d.objeto('cp', 'ControladorPrestamos')
d.objeto('in', 'Instituto')
d.objeto('ca', 'Catalogo')
d.objeto('so', 'Socio', 'socio')
d.objeto('pr', 'Prestamo', 'prestamo')
d.objeto('de', 'Devolucion', 'devolucion')
d.objeto('mu', 'Cargo', 'multa')
d.objeto('cg', 'Cargo', 'cargoPorDaño')
d.objeto('re', 'Recurso', 'recurso')
d.objeto('rv', 'Reserva', 'reserva')
d.objeto('sn', 'ServicioNotificaciones')
d.objeto('aw', 'AdaptadorWhatsApp')

with d.mensaje('cp', 'registrarDevolucion(dni, codigo, condicion, obs, cargo)'):
    d.mensaje('in', 'socio := buscarSocio(dni)')
    with d.mensaje('in', 'recurso := buscarRecurso(codigo)'):
        d.mensaje('ca', 'recurso := buscar(codigo)')
    d.mensaje('so', 'prestamo := prestamoActivoDe(recurso)')
    with d.mensaje('pr', 'devolucion := registrarDevolucion(hoy, condicion, obs, multaPorDia)'):
        d.crea('de', 'create(fecha, cond, obs)')
        d.mensaje('pr', 'dias := diasDeAtraso(fecha)')
        with d.mensaje('de', 'agregarCargo(MultaPorAtraso, dias * tarifa)', si='dias > 0'):
            d.crea('mu', 'create(motivo, monto)')
    with d.extiende('Registrar Cargo por Daño'):
        with d.mensaje('de', 'agregarCargo(Daño, cargo)', si='condicion = Dañado'):
            d.crea('cg', 'create(motivo, monto)')
    with d.mensaje('re', 'reserva := recibir(devolucion)'):
        d.mensaje('de', 'conDaño := tieneDaño()')
        with d.incluye('Asignar Recurso al Siguiente Socio'):
            with d.mensaje('re', 'reserva := liberar(fecha)', si='sin daño ni faltantes'):
                d.mensaje('rv', 'habilitarRetiro(limite)', si='hay reservas pendientes')
    with d.incluye('Asignar Recurso al Siguiente Socio'):
        with d.incluye('Notificar al Socio'):
            with d.mensaje('sn', 'avisarRecursoDisponible(reserva, recurso)', si='hay reserva'):
                d.mensaje('aw', 'enviar(celular, texto)')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'ejemplo-base.png')
