"""Ejemplos de una aplicacion real, sin diagrama de clases: los estados de un trabajo y de una orden de compra de una cerrajeria.

Uso: python3 ejemplos_cerrajeria.py carpeta
"""
import sys
from pathlib import Path
from estados import Estados

CARPETA = Path(sys.argv[1] if len(sys.argv) > 1 else '.')


def trabajo():
    d = Estados(1330, 470, 'Trabajo')
    d.inicio('I', 45, 185)
    d.compuesto('SE', 100, 90, 670, 150, 'Sin entregar')
    d.estado('PE', 130, 160, 'Pendiente')
    d.estado('CU', 375, 160, 'En curso')
    d.estado('LI', 620, 160, 'Listo')
    d.estado('EN', 1110, 160, 'Entregado')
    d.estado('CA', 630, 380, 'Cancelado')
    d.fin('F', 450, 405)
    d.transicion('I', 'PE')
    d.transicion('PE', 'CU', 'empezar')
    d.transicion('CU', 'LI', 'terminar')
    d.transicion('SE', 'EN', 'entregar', accion='descontar los productos del stock', camino=[('der', 175), ('izq', 175)])
    d.transicion('EN', 'LI', 'deshacer entrega', accion='devolver los productos al stock', camino=[('izq', 195), ('der', 195)], en=(940, 214, 'middle'))
    d.transicion('SE', 'CA', 'cancelar', accion='devolver la seña', camino=[('abajo', 690), ('arriba', 690)], lado='izq')
    d.transicion('EN', 'CA', 'cancelar', accion='devolver lo pagado y los productos al stock', camino=[('abajo', 1170), ('der', 405)])
    d.transicion('CA', 'F')
    d.guardar(CARPETA / 'ejemplo-trabajo.png')


def orden_de_compra():
    d = Estados(1130, 470, 'Orden de Compra')
    d.inicio('I', 45, 235)
    d.estado('PE', 250, 210, 'PENDIENTE', ancho=220)
    d.estado('RE', 840, 130, 'RECIBIDA')
    d.estado('CA', 840, 330, 'CANCELADA')
    d.fin('F', 1070, 255)
    d.transicion('I', 'PE')
    d.transicion('PE', 'PE', 'modificar orden', camino='abajo')
    d.transicion('PE', 'PE', 'registrar recepción', si='sigue faltando algo', accion='sumar al stock lo que llegó', camino='arriba')
    d.transicion('PE', 'RE', 'registrar recepción', si='llegó todo', accion='sumar al stock lo que llegó', camino=[('der', 224), (520, None), ('izq', 145)])
    d.transicion('PE', 'RE', 'no esperar lo que falta', camino=[('der', 235), ('abajo', 900)])
    d.transicion('PE', 'CA', 'cancelar orden', camino=[('der', 246), (520, None), ('izq', 355)])
    d.transicion('RE', 'F', camino=[('der', 155), ('arriba', 1070)])
    d.transicion('CA', 'F', camino=[('der', 355), ('abajo', 1070)])
    d.guardar(CARPETA / 'ejemplo-orden-de-compra.png')


trabajo()
orden_de_compra()
