"""Controlar Vencimientos: loop, uno adentro de otro, y avisos asincronos a un objeto activo.

Uso: python3 secuencia_vencimientos.py imagen clases.resumen.json     (con ServicioNotificaciones como clase activa)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/diagrama-de-secuencia/scripts'))
from secuencia import Secuencia

d = Secuencia('Controlar Vencimientos', sys.argv[2])
d.actor('Reloj', 'sistema')
d.objeto('cv', 'ControladorVencimientos')
d.objeto('in', 'Instituto')
d.objeto('so', 'Socio', 'socio')
d.objeto('pr', 'Prestamo', 'prestamo')
d.objeto('re', 'Recurso', 'recurso')
d.objeto('rv', 'Reserva', 'reserva')
d.objeto('sn', 'ServicioNotificaciones')
d.objeto('aw', 'AdaptadorWhatsApp')


def avisar(texto, si=None):
    with d.incluye('Notificar al Socio'):
        with d.mensaje('sn', texto, si=si, asincrono=True):
            d.mensaje('aw', 'enviar(celular, texto)')


with d.mensaje('cv', 'controlarVencimientos(hoy)'):
    d.mensaje('in', 'socios()', devuelve='socios')
    with d.por_cada('socio en socios'):
        d.mensaje('so', 'prestamosActivos()', devuelve='prestamos')
        with d.por_cada('prestamo en prestamos'):
            d.mensaje('pr', 'porVencer(hoy)')
            avisar('avisarPrestamoPorVencer(socio, prestamo)', si='por vencer')
            d.mensaje('pr', 'estaVencido(hoy)')
            avisar('avisarPrestamoVencido(socio, prestamo)', si='vencido')
    d.mensaje('in', 'recursosReservados()', devuelve='recursos')
    with d.por_cada('recurso en recursos'):
        with d.mensaje('re', 'reservaPorVencer(hoy)', devuelve='reserva'):        # antes de vencer: la que se habilite recien no recibe los dos avisos
            d.mensaje('rv', 'porVencer(hoy)')
        avisar('avisarReservaPorVencer(reserva, recurso)', si='hay reserva por vencer')
        with d.incluye('Asignar Recurso al Siguiente Socio'):
            with d.mensaje('re', 'vencerReserva(hoy)', devuelve='reserva'):
                d.mensaje('rv', 'estaVencida(hoy)')
                d.mensaje('rv', 'vencer()', si='vencida')
                with d.mensaje('re', 'liberar(hoy)', si='vencida', devuelve='reserva'):
                    d.mensaje('rv', 'habilitarRetiro(limite)', si='hay otra pendiente')
            avisar('avisarRecursoDisponible(reserva, recurso)', si='hay reserva')
d.guardar(sys.argv[1])
