"""Diagrama de referencia: prestamo de recursos de un Instituto de Jardineria. Es el estilo aprobado."""
import sys
from casos_de_uso import CasosDeUso

d = CasosDeUso(1660, 1110)
d.limite(300, 40, 1040, 915, 'Sistema de gestión de recursos del Instituto')
d.actor('en', 130, 300, 'Encargado')
d.actor('so', 130, 645, 'Socio')
d.actor('re', 130, 880, 'Reloj', tipo='sistema')
d.actor('wa', 1510, 780, 'WhatsApp', tipo='sistema', rol='apoyo')

d.caso('rd', 520, 170, 'Registrar Devolución', puntos=['Condición de devolución'])
d.caso('gr', 520, 315, 'Gestionar Recursos')
d.caso('gs', 520, 420, 'Gestionar Socios')
d.caso('cr', 520, 540, 'Cancelar Reserva')
d.caso('rr', 520, 645, 'Reservar Recurso')
d.caso('sp', 520, 750, 'Solicitar Préstamo')
d.caso('cv', 520, 880, 'Controlar Vencimientos')
d.caso('cd', 1140, 170, 'Registrar Cargo por Daño', subfuncion=True)
d.caso('as', 1140, 460, 'Asignar Recurso\nal Siguiente Socio', subfuncion=True)
d.caso('ns', 1140, 780, 'Notificar al Socio', subfuncion=True)

d.comunica('en', 'rd', 'gr', 'gs')
d.comunica('so', 'cr', 'rr', 'sp')
d.comunica('re', 'cv')
d.comunica('wa', 'ns')
d.extiende('cd', 'rd', 'Condición de devolución', 'si la herramienta está dañada')
for base in ('rd', 'gr', 'cr', 'cv'):
    d.incluye(base, 'as')
d.incluye('cv', 'ns')
d.incluye('as', 'ns')
d.referencias(60, 1005)
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'ejemplo-base.png')
