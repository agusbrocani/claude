"""Diagrama de referencia: los estados de una Reserva, del Instituto de Jardineria."""
import sys
from pathlib import Path
from estados import Estados

CLASES = sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / 'assets' / 'ejemplo-clases.json'
d = Estados(1300, 420, 'Reserva', clases=CLASES)
d.inicio('I', 45, 185)
d.compuesto('AC', 100, 90, 690, 150, 'Activa')
d.estado('PE', 130, 160, 'Pendiente')
d.estado('DI', 550, 160, 'DisponibleParaRetirar')
d.estado('CO', 1060, 100, 'Concretada')
d.estado('VE', 1060, 220, 'Vencida')
d.estado('CA', 385, 335, 'Cancelada')
d.fin('F1', 1250, 185)
d.fin('F2', 585, 360)

d.transicion('I', 'PE')
d.transicion('PE', 'DI', 'habilitarRetiro(limite)', accion='fechaLimite = limite')
d.transicion('DI', 'CO', 'concretar()', camino=[('der', 175), (830, None), ('izq', 125)])
d.transicion('DI', 'VE', 'vencer()', si='hoy > fechaLimite', camino=[('der', 195), (830, None), ('izq', 245)])
d.transicion('AC', 'CA', 'cancelar()')                # desde el borde: vale en Pendiente y en DisponibleParaRetirar
d.transicion('CO', 'F1', camino=[('der', 125), ('arriba', 1250)])
d.transicion('VE', 'F1', camino=[('der', 245), ('abajo', 1250)])
d.transicion('CA', 'F2')
d.guardar(sys.argv[1] if len(sys.argv) > 1 else 'ejemplo-base.png')
