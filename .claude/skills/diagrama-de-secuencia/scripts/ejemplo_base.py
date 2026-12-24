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
    d.mensaje('in', 'buscarSocio(dni)', devuelve='socio')
    with d.mensaje('in', 'buscarRecurso(codigo)', devuelve='recurso'):
        d.mensaje('ca', 'buscar(codigo)', devuelve='recurso')
    d.mensaje('so', 'prestamoActivoDe(recurso)', devuelve='prestamo')
    with d.mensaje('pr', 'registrarDevolucion(fecha, cond, obs, tarifa)', devuelve='devolucion'):
        d.crea('de', 'create(fecha, condicion, observacion)')
        d.mensaje('pr', 'diasDeAtraso(fecha)')
        with d.mensaje('de', 'agregarCargo(motivo, monto)', si='hay atraso'):
            d.crea('mu', 'create(motivo, monto)')
    with d.extiende('Registrar Cargo por Daño'):
        with d.mensaje('de', 'agregarCargo(motivo, monto)', si='condicion = Dañado'):
            d.crea('cg', 'create(motivo, monto)')
    with d.mensaje('re', 'recibir(devolucion)', devuelve='reserva'):
        d.mensaje('de', 'tieneDaño()')
        with d.alt():
            with d.rama('con daño o faltantes'):
                d.mensaje('re', 'enviarAMantenimiento()')
            with d.rama('en buen estado'):
                with d.incluye('Asignar Recurso al Siguiente Socio'):
                    with d.mensaje('re', 'liberar(hoy)', devuelve='reserva'):
                        d.mensaje('rv', 'habilitarRetiro(limite)', si='hay reservas pendientes')
    with d.incluye('Asignar Recurso al Siguiente Socio'):
        with d.incluye('Notificar al Socio'):
            with d.mensaje('sn', 'avisarRecursoDisponible(reserva, recurso)', si='hay reserva'):
                d.mensaje('aw', 'enviar(celular, texto)')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'ejemplo-base.png')
