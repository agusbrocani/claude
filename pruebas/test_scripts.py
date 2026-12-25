"""Pruebas de los scripts de las skills.

Uso: python3 -m unittest discover pruebas
Necesitan lo mismo que las skills que dibujan: Python 3.10 o mas, Pillow y Chrome, Edge o Chromium.
"""
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / '.claude' / 'skills'
CLASES, CASOS = SKILLS / 'diagrama-de-clases', SKILLS / 'diagrama-de-casos-de-uso'
ESPEC, CONSISTENCIA = SKILLS / 'especificacion-de-casos-de-uso', SKILLS / 'consistencia-de-diagramas'
SECUENCIA, ESTADOS = SKILLS / 'diagrama-de-secuencia', SKILLS / 'diagrama-de-estados'
for d in (CLASES, CASOS, ESPEC, CONSISTENCIA, SECUENCIA, ESTADOS):
    sys.path.insert(0, str(d / 'scripts'))

import casos_de_uso
import estados
import secuencia
import uml
import verificar_especificacion as espec
import verificar_sistema as sistema

EJEMPLO = (ESPEC / 'references' / 'ejemplo.md').read_text(encoding='utf-8')


def guardar(d):
    """Guarda sin abrir el navegador y devuelve los avisos."""
    d._png = lambda svg, ruta: None
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit):
        d.guardar(str(Path(t) / 'd.png'))
    return d.avisos


def correr(*args, cwd=None):
    return subprocess.run([sys.executable, '-B', *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding='utf-8')


class NombresDeCasos(unittest.TestCase):
    def avisos(self, nombre):
        d = casos_de_uso.CasosDeUso(1500, 900)
        d.caso('C', 500, 300, nombre)
        return [a for a in d.avisos if 'infinitivo' in a]

    def test_acepta_infinitivos(self):
        for n in ('Solicitar Préstamo', 'Vender Entrada', 'Emitir Factura', 'Freír Papas'):
            self.assertEqual(self.avisos(n), [], n)

    def test_acepta_reflexivos(self):
        for n in ('Registrarse', 'Inscribirse a Curso', 'Inscribirse\na Curso', 'Reponerse'):
            self.assertEqual(self.avisos(n), [], n)

    def test_rechaza_lo_que_no_es_infinitivo(self):
        for n in ('Registro de Socio', 'Préstamos', 'Registra Socio', 'Clase de Yoga', 'Envase Nuevo', 'Se Registra', 'Registrarme'):
            self.assertTrue(self.avisos(n), n)


class Cardinalidades(unittest.TestCase):
    def avisos(self, a, b):
        d = uml.Diagrama(900, 400)
        d.clase('A', 40, 40, 'Pedido')
        d.clase('B', 600, 40, 'Linea')
        d.relacion('A', 'B', 'Tiene', a, b, [('der', 60), ('izq', 60)])
        return [x for x in d.avisos if 'cardinalidad' in x]

    def test_acepta_las_validas(self):
        for c in ('1', '4', '0..1', '2..5', '3..3', '0..*', '1..*', '0..* {ordenada}', '1..* {sin repetidos}', '9..10'):
            self.assertEqual(self.avisos('1', c), [], c)
            self.assertEqual(self.avisos(c, '1'), [], c)

    def test_rechaza_las_invalidas(self):
        for c in ('banana', '3..1', '10..9', '*', '* {ordenada}', '*..1', '', None, '1..', '..1', '1...*', '1..n', '-1', '0,1', '1 ordenada'):
            self.assertTrue(self.avisos('1', c), c)
            self.assertTrue(self.avisos(c, '1'), c)


class Especificacion(unittest.TestCase):
    def avisos(self, *cambios):
        t = EJEMPLO
        for a, b in cambios:
            self.assertIn(a, t)
            t = t.replace(a, b, 1)
        with tempfile.TemporaryDirectory() as c:
            f = Path(c) / 'e.md'
            f.write_text(t, encoding='utf-8')
            self.resumen = espec.resumir(f)
            return espec.verificar(f)

    def paso8(self, texto):
        return self.avisos(('El **sistema** **muestra** el resumen de la devolución.', texto))

    def test_ejemplo_aprobado(self):
        self.assertEqual(self.avisos(), [])

    def test_rechaza_acciones_internas(self):
        for t in ('El sistema persiste la devolución en la base de datos.', 'El **sistema** **almacena** la devolución.',
                  'El sistema graba la devolución.', 'El sistema crea la devolución.', 'El sistema marca el préstamo como devuelto.',
                  'El sistema comprueba la condición.', 'El sistema muestra el resumen y elimina el préstamo.',
                  'El sistema registra la devolución.', 'El sistema deja la devolución en la base de datos.',
                  'El sistema la registra.', 'El sistema automáticamente calcula la multa.', 'El sistema, si hay atraso, calcula la multa.',
                  'El sistema muestra el préstamo que registra el atraso y elimina la reserva.',
                  'El sistema muestra el préstamo que eligió el socio, registra la devolución y muestra el mensaje.',
                  'El sistema muestra si hay atraso y registra la devolución.'):
            self.assertTrue(any('interno' in a for a in self.paso8(t)), t)

    def test_rechaza_acciones_internas_en_alternativos(self):
        av = self.avisos(('**muestra** el mensaje *“Describa el daño”*.', '**guarda** el daño.'))
        self.assertTrue(any('interno' in a for a in av))

    def test_no_avisa_de_mas(self):
        for t in ('El sistema muestra la patente, la marca y el modelo.', 'El sistema muestra la patente, marca y modelo.',
                  'El sistema muestra la consulta, la reserva y la orden.', 'El sistema muestra el mensaje *“Se guarda el lunes”*.',
                  'El sistema imprime el comprobante.', 'El sistema muestra una fecha válida y carga los turnos.',
                  'El sistema pregunta si guarda los cambios.', 'El sistema pregunta si guarda los cambios y cierra la sesión.',
                  'El sistema muestra el préstamo que registra el atraso.', 'El sistema muestra los turnos que el médico asigna.',
                  'El sistema muestra el resumen, que calcula el recargo, y carga los medios de pago.'):
            self.assertEqual(self.paso8(t), [], t)

    def test_fecha(self):
        for f in ('01/01/2026', '29/02/2028', '31/12/2025'):
            self.assertEqual(self.avisos(('22/12/2026', f)), [], f)
        for f in ('ayer', '31/02/2026', '29/02/2026', '2026-12-22', '1/1/2026', '22/12/26', '12/22/2026', '22/12/2026 aprox.', '[DD/MM/AAAA]'):
            self.assertTrue(any('fecha' in a.lower() for a in self.avisos(('22/12/2026', f))), f)

    def precondicion(self, texto):
        m = re.search(r'## Precondiciones\n\n(.*?)\n\n', EJEMPLO, re.S)
        return self.avisos((m[1], texto))

    def test_precondicion_con_estado(self):
        self.assertEqual(self.precondicion('- Solicitar Préstamo: el socio tiene un préstamo activo'), [])
        self.assertEqual(self.resumen['precondiciones'], ['Solicitar Préstamo'])

    def test_estado_con_comas(self):
        self.assertEqual(self.precondicion('- Solicitar Préstamo: el socio tiene un préstamo activo, vencido o no; sin devolver\n'
                                           '- Iniciar Sesión: el Encargado está identificado'), [])
        self.assertEqual(self.resumen['precondiciones'], ['Solicitar Préstamo', 'Iniciar Sesión'])

    def test_precondicion_sin_estado(self):
        for t in ('- Solicitar Préstamo', '- Solicitar Préstamo:', '- Iniciar Sesión: identificado\n- Solicitar Préstamo'):
            av = self.precondicion(t)
            self.assertEqual(len([a for a in av if 'estado' in a and 'Solicitar Préstamo' in a]), 1, t)
            self.assertIn('Solicitar Préstamo', self.resumen['precondiciones'])

    def test_sin_precondiciones(self):
        for t in ('- No tiene', 'No tiene', '- No tiene.'):
            self.assertEqual(self.precondicion(t), [], t)
            self.assertEqual(self.resumen['precondiciones'], [], t)


class CodigoDeSalida(unittest.TestCase):
    """Con avisos terminan con error, pero despues de dejar la imagen y el resumen. Una NOTA no es un error."""
    BIEN = {
        'uml': "d=Diagrama(900,400)\nd.clase('A',40,40,'Pedido')\nd.clase('B',600,40,'Linea')\n"
               "d.interfaz('I',300,250,'Canal',['+ enviar()'])\nd.relacion('A','B','Tiene','1','1..*',[('der',60),('izq',60)])\n"
               "d.relacion('A','I','Usa','1','1',[('abajo',100),(None,300),('izq',300)])\n",
        'casos_de_uso': "d=CasosDeUso(1500,700)\nd.limite(300,40,900,500,'Sistema')\nd.actor('S',100,200,'Socio')\n"
                        "d.caso('C',600,200,'Pedir Turno')\nd.caso('V',1000,200,'Ver Agenda',subfuncion=True)\n"
                        "d.comunica('S','C')\nd.incluye('C','V')\n",
    }
    MAL = {'uml': "d.clase('S',40,250,'Suelta')\n", 'casos_de_uso': "d.actor('X',100,450,'Nadie')\n"}

    def dibujar(self, modulo, extra=''):
        carpeta = {'uml': CLASES, 'casos_de_uso': CASOS}[modulo] / 'scripts'
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / 's.py').write_text(f'import sys\nsys.path.insert(0, {str(carpeta)!r})\nfrom {modulo} import *\n'
                                          f"{self.BIEN[modulo]}{extra}d.guardar('d.png')\n", encoding='utf-8')
            r = correr('s.py', cwd=t)
            img, res = Path(t) / 'd.png', Path(t) / 'd.resumen.json'
            self.assertTrue(img.exists() and img.stat().st_size > 1000, r.stderr)
            self.assertEqual(bool(json.loads(res.read_text(encoding='utf-8'))['avisos']), bool(extra), r.stdout)
            return r

    def test_ok_y_nota(self):
        for m in self.BIEN:
            r = self.dibujar(m)
            self.assertIn('NOTA', r.stdout, m)
            self.assertEqual(r.returncode, 0, m + r.stdout)

    def test_con_avisos(self):
        for m in self.BIEN:
            r = self.dibujar(m, self.MAL[m])
            self.assertIn('AVISO', r.stdout, m)
            self.assertNotEqual(r.returncode, 0, m)
            self.assertNotIn('Traceback', r.stderr, m)


class Clases(unittest.TestCase):
    def diagrama(self, metodos=(), pasos=None):
        d = uml.Diagrama(1100, 760)
        d.clase('C', 40, 40, 'ControladorPagos', [], ['+ responderPresupuesto(c)', *metodos], 'controlador', ancho=300)
        d.clase('O', 40, 240, 'Orden', ['- total: Dinero'], ancho=200)
        d.interfaz('M', 620, 40, 'MedioDePago', ['+ cobrar(importe)'], ancho=220)
        d.clase('E', 500, 300, 'Efectivo', [], ['+ cobrar(importe)'], 'fabricacion', ancho=180)
        d.clase('T', 760, 300, 'Tarjeta', [], ['+ cobrar(importe)'], 'fabricacion', ancho=180)
        d.relacion('C', 'O', 'Consulta', '1', '1', [('abajo', 140), ('arriba', 140)])
        d.relacion('C', 'M', 'Cobra con', '1', '1..*', [('der', 90), ('izq', 90)])
        d.implementa(['E', 'T'], 'M')
        d.referencias(600, 520)
        d.verificar_casos(['Responder Presupuesto'], **({'pasos': pasos} if pasos else {}))
        return guardar(d)

    def test_varias_clases_implementan_una_interfaz(self):
        self.assertEqual(self.diagrama(), [])

    def test_consulta_que_respalda_un_paso(self):
        m = ['+ consultarPresupuesto(c)']
        self.assertEqual(self.diagrama(m, {'Responder Presupuesto': ['consultarPresupuesto']}), [])
        self.assertTrue(self.diagrama(m))
        self.assertTrue(self.diagrama((), {'Responder Presupuesto': ['consultarPresupuesto']}))


class Sistema(unittest.TestCase):
    """Un sistema consistente da OK, y cada inconsistencia da un aviso."""
    def setUp(self):
        leer = lambda f: json.loads(f.read_text(encoding='utf-8'))
        self.d = leer(CASOS / 'assets' / 'ejemplo-base.resumen.json')
        self.c = leer(CLASES / 'assets' / 'ejemplo-base.resumen.json')
        self.e = leer(ESPEC / 'references' / 'ejemplo.resumen.json')
        self.s = leer(SECUENCIA / 'assets' / 'ejemplo-base.resumen.json')
        self.t = leer(ESTADOS / 'assets' / 'ejemplo-base.resumen.json')
        self.sin = set()

    def avisos(self):
        with tempfile.TemporaryDirectory() as t:
            rutas = []
            for n, j in (('d', self.d), ('c', self.c), ('e', self.e), ('s', self.s), ('t', self.t)):
                if n in self.sin:
                    continue
                rutas.append(Path(t) / f'{n}.resumen.json')
                rutas[-1].write_text(json.dumps(j), encoding='utf-8')
            partes, mal = sistema.leer(rutas)
            return mal + sistema.comparar(*partes)

    def test_ejemplos_consistentes(self):
        self.assertEqual(self.avisos(), [])

    def test_inconsistencias(self):
        def cambio(f):
            self.setUp()
            f()
            return self.avisos()
        casos = {
            'metodo renombrado': lambda: self.c['controladores']['ControladorPrestamos'].__setitem__(1, 'devolver'),
            'metodo de mas': lambda: self.c['controladores']['ControladorPrestamos'].append('emitirReporte'),
            'actor distinto': lambda: self.e.update(principales=['Socio Nuevo']),
            'caso que no esta': lambda: self.e.update(nombre='Devolver Recurso'),
            'punto de extension distinto': lambda: self.e.update(puntos=['Otro']),
            'include que falta': lambda: self.e.update(incluidos=[]),
            'precondicion que no es un caso': lambda: self.e.update(precondiciones=['Prestar']),
            'externo sin unir': lambda: self.e.update(externos=['Banco']),
            'tipo que no coincide': lambda: self.e.update(tipo='Include'),
            'secuencia con otro nombre': lambda: self.s.update(caso='Registrar devolucion'),
            'secuencia con otro actor': lambda: self.s.update(actor='Socio'),
            'secuencia sin el include': lambda: self.s.update(incluye=['Notificar al Socio']),
            'secuencia sin el include del incluido': lambda: self.s.update(incluye=['Asignar Recurso al Siguiente Socio']),
            'secuencia sin el extend': lambda: self.s.update(extiende=[]),
            'secuencia con un include de mas': lambda: self.s['incluye'].append('Pagar'),
            'secuencia de un caso de subfuncion': lambda: self.s.update(caso='Notificar al Socio'),
            'secuencia sin el adaptador': lambda: self.s['participantes'].remove('AdaptadorWhatsApp'),
            'secuencia sin diagrama de clases': lambda: self.sin.add('c'),
            'firma que cambio en clases': lambda: self.c['clases']['Socio'].__setitem__(
                self.c['clases']['Socio'].index('+ prestamoActivoDe(recurso): Prestamo [0..1]'), '+ prestamoActivoDe(codigo): Prestamo [0..1]'),
            'atributo renombrado que usa un create': lambda: self.c['clases']['Cargo'].__setitem__(
                self.c['clases']['Cargo'].index('- monto: Dinero'), '- importe: Dinero'),
            'relacion que se quito en clases': lambda: self.c['relaciones'].remove(['Instituto', 'Catalogo']),
            'herencia que se quito en clases': lambda: self.c['hereda'].remove(['AdaptadorWhatsApp', 'CanalDeMensajes']),
            'clase que se quito': lambda: self.c['clases'].pop('Catalogo'),
            'clase creada que paso a abstracta': lambda: self.c['abstractas'].append('Cargo'),
            'consulta nueva sin mensaje del actor': lambda: (self.c['controladores']['ControladorPrestamos'].append('consultarPrestamos'),
                                                             self.c.update(pasos={'Registrar Devolución': ['consultarPrestamos']})),
            'clase que paso a activa': lambda: self.c.update(activas=['ServicioNotificaciones']),
            'estados de una clase que no esta': lambda: self.t.update(sujeto='Turno'),
            'estado renombrado en clases': lambda: self.c['clases']['EstadoReserva'].__setitem__(0, 'EnEspera'),
            'estado nuevo en clases': lambda: self.c['clases']['EstadoReserva'].append('Rechazada'),
            'enumeracion que se quito': lambda: self.c['clases'].pop('EstadoReserva'),
            'evento que cambio en clases': lambda: self.c['clases']['Reserva'].__setitem__(
                self.c['clases']['Reserva'].index('+ vencer()'), '+ vencer(hoy)'),
            'estados hecho sin el diagrama de clases': lambda: self.t['usa'].update(clases=False),
            'estados de un caso que no esta': lambda: self.t.update(de='caso', sujeto='Reservar recurso'),
            'externo unido y no nombrado': lambda: (self.d['comunica'].append(['WhatsApp', 'Registrar Devolución']),
                                                   self.e.update(texto=self.e['texto'] + ' WhatsApp')),
        }
        for n, f in casos.items():
            self.assertTrue(cambio(f), n)

    def test_puede_faltar_cualquiera(self):
        for sin in ({'s'}, {'d'}, {'e'}, {'t'}, {'d', 'e'}, {'c', 's'}):
            self.setUp()
            self.sin = sin
            self.assertEqual(self.avisos(), [], sin)

    def test_consulta_declarada(self):
        self.c['controladores']['ControladorPrestamos'].append('consultarPrestamos')
        self.c['pasos'] = {'Registrar Devolución': ['consultarPrestamos']}
        self.s['eventos'].append('consultarPrestamos')
        self.assertEqual(self.avisos(), [])


class Secuencia(unittest.TestCase):
    """Cada mensaje se controla contra el diagrama de clases."""
    CLASES = {
        'diagrama': 'clases', 'avisos': [], 'casos': ['Cobrar Orden'], 'pasos': {},
        'gestionar': {'Gestionar Ordenes': ['registrarOrden', 'anularOrden']},
        'clases': {'Controlador': ['+ cobrarOrden(numero, medio): Recibo', '+ registrarOrden(datos)', '+ anularOrden(numero)'],
                   'Taller': ['- iva: Dinero', '+ buscarOrden(numero): Orden [0..1]', '+ ordenes(): Orden [0..*]', '+ nueva(datos): Orden'],
                   'Orden': ['- total: Dinero', '- calcular(): Dinero', '# revisar()', '+ cobrar(medio, extra: Mapa<Texto, Entero>): Recibo', '+ anular()'],
                   'OrdenUrgente': ['+ apurar()'], 'Recibo': ['- fecha: Fecha'], 'Medio': ['+ pagar(monto)'], 'Efectivo': ['+ pagar(monto)'],
                   'Suelta': ['+ algo()'], 'Estado': ['Abierta', 'Cerrada']},
        'controladores': {'Controlador': ['cobrarOrden', 'registrarOrden', 'anularOrden']},
        'relaciones': [['Controlador', 'Taller'], ['Taller', 'Orden'], ['Orden', 'Recibo'], ['Orden', 'Medio']],
        'hereda': [['OrdenUrgente', 'Orden'], ['Efectivo', 'Medio']],
        'roles': {'Controlador': 'controlador', 'Estado': 'enumeracion'}, 'abstractas': ['Medio']}

    def avisos(self, dibujar, caso='Cobrar Orden', idioma='es', **cambios):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / 'c.resumen.json'
            f.write_text(json.dumps({**self.CLASES, **cambios}), encoding='utf-8')
            d = secuencia.Secuencia(caso, f, idioma)
        d.actor('Cajero')
        d.objeto('c', 'Controlador')
        dibujar(d)
        self.d = d
        return guardar(d)

    def cobrar(self, d, dentro=lambda d: None, buscar='buscarOrden(numero)', cobrar='cobrar(medio, extra)', trae='orden', de_la_orden=lambda d: None,
               evento='cobrarOrden(numero, medio)', clase='Orden'):
        d.objeto('t', 'Taller')
        d.objeto('o', clase, 'orden')
        d.objeto('r', 'Recibo', 'recibo')
        with d.mensaje('c', evento):
            d.mensaje('t', buscar, devuelve=trae)
            with d.mensaje('o', cobrar, devuelve='recibo'):
                d.crea('r')
                de_la_orden(d)
            dentro(d)

    def test_bien(self):
        self.assertEqual(self.avisos(self.cobrar), [])

    def test_firma(self):
        for cambio, dice in (({'buscar': 'traerOrden(numero)'}, 'no tiene'), ({'buscar': 'buscarOrden()'}, 'parametros'),
                             ({'cobrar': 'cobrar(medio)'}, 'parametros'), ({'cobrar': 'x = cobrar(medio, extra)'}, 'escribirlo como'),
                             ({'cobrar': 'recibo := cobrar(medio, extra)'}, 'escribirlo como'),
                             ({'trae': 'recibo'}, 'devuelve'), ({'evento': 'pagarOrden(numero)'}, 'no es un metodo del caso'),
                             ({'dentro': lambda d: d.mensaje('o', 'anular()', devuelve='recibo')}, 'no devuelve nada'),
                             ({'dentro': lambda d: d.mensaje('o', 'calcular()', devuelve='monto')}, 'privado'),
                             ({'dentro': lambda d: d.mensaje('o', 'revisar()')}, 'protegido'),
                             ({'dentro': lambda d: d.mensaje('o', 'getTotal()')}, 'no tiene')):
            av = self.avisos(lambda d: self.cobrar(d, **cambio))
            self.assertTrue(any(dice in a for a in av), (cambio, av))

    def test_parametros_iguales_a_los_de_clases(self):
        for x in ({'cobrar': 'cobrar(extra, medio)'}, {'cobrar': 'cobrar(efectivo, extra)'}, {'buscar': 'buscarOrden(nro)'}, {'evento': 'cobrarOrden(numero, tarjeta)'}):
            self.assertTrue(any('los parametros de' in a for a in self.avisos(lambda d: self.cobrar(d, **x))), x)

    def test_parametros_de_create(self):
        def f(texto, **cambios):
            def g(d):
                d.objeto('t', 'Taller')
                d.objeto('o', 'Orden', 'orden')
                d.objeto('r', 'Recibo', 'recibo')
                with d.mensaje('c', 'cobrarOrden(numero, medio)'):
                    d.mensaje('t', 'buscarOrden(numero)', devuelve='orden')
                    with d.mensaje('o', 'cobrar(medio, extra)'):
                        d.crea('r', texto)
            return self.avisos(g, **cambios)
        for t in ('create(fecha)', 'create(orden, fecha)', 'create()'):      # atributo, objeto relacionado
            self.assertEqual(f(t), [], t)
        for t in ('create(dia)', 'create(taller)', 'create(fecha, monto)'):
            self.assertTrue(any('no es un atributo' in a for a in f(t)), t)
        con = {**self.CLASES['clases'], 'Recibo': ['- fecha: Fecha', '+ Recibo(fecha: Fecha, copia: Booleano)']}
        self.assertEqual(f('create(fecha, copia)', clases=con), [])
        self.assertTrue(any('constructor' in a for a in f('create(fecha)', clases=con)))

    def test_conoce_lo_que_recibe_en_un_parametro_con_tipo(self):
        c = {**self.CLASES['clases'], 'Suelta': ['+ algo(o: Orden)']}
        def g(d):
            self.cobrar(d, dentro=dentro)
            d.objeto('s', 'Suelta')
        def dentro(d):
            with d.mensaje('s', 'algo(o)'):
                d.mensaje('o', 'anular()')
        self.assertEqual(self.avisos(g, clases=c, relaciones=self.CLASES['relaciones'] + [['Controlador', 'Suelta']]), [])

    def test_privado_a_si_mismo_y_heredado(self):
        self.assertEqual(self.avisos(lambda d: self.cobrar(d, de_la_orden=lambda d: d.mensaje('o', 'calcular()', devuelve='monto'))), [])

        def urgente(d):
            self.cobrar(d, dentro=lambda d: d.mensaje('u', 'anular()', por_cada='urgente en ordenes'))
            d.objeto('u', 'OrdenUrgente', 'urgente')
        self.assertTrue(any('no conoce "ordenes"' in a for a in self.avisos(urgente)))

    def test_visibilidad(self):
        def con(clase, nombre, texto, quien='dentro'):
            def f(d):
                self.cobrar(d, **{quien: lambda d: d.mensaje('x', texto)})
                d.objeto('x', clase, nombre)
            return self.avisos(f)
        self.assertTrue(any('no conoce' in a for a in con('Suelta', '', 'algo()')))
        self.assertTrue(any('no conoce' in a for a in con('Suelta', 'suelta', 'algo()')))
        self.assertTrue(any('no conoce' in a for a in con('Efectivo', '', 'pagar(monto)')))        # el controlador no se relaciona con Medio
        self.assertEqual(con('Efectivo', 'medio', 'pagar(monto)'), [])                                # pero lo recibio como parametro
        self.assertEqual(con('Efectivo', '', 'pagar(monto)', 'de_la_orden'), [])                     # y Orden si se relaciona con su interfaz

    def test_creacion(self):
        def antes(d):
            d.objeto('t', 'Taller')
            d.objeto('o', 'Orden', 'orden')
            with d.mensaje('c', 'cobrarOrden(numero, medio)'):
                d.mensaje('o', 'anular()')
                with d.mensaje('t', 'nueva(datos)', devuelve='orden'):
                    d.crea('o', 'create(total)')
        self.assertTrue(any('todavia no fue creado' in a for a in self.avisos(antes)))

        def abstracta(d):
            self.cobrar(d, de_la_orden=lambda d: d.crea('m'))
            d.objeto('m', 'Medio', 'medio')
        self.assertTrue(any('abstracta' in a for a in self.avisos(abstracta)))

        def ajena(d):
            self.cobrar(d, dentro=lambda d: d.crea('s'))
            d.objeto('s', 'Suelta', 'suelta')
        self.assertTrue(any('no se relacionan' in a for a in self.avisos(ajena)))

    def test_nombre_del_caso(self):
        for n, dice in (('cobrar orden', '"Cobrar Orden"'), ('Cobrar Órden', '"Cobrar Orden"'), ('Emitir Recibo', 'no es un caso')):
            self.assertTrue(any(dice in a for a in self.avisos(self.cobrar, n)), n)

    def test_gestionar_lleva_todas_las_operaciones(self):
        def alta(d, baja=True):
            d.objeto('t', 'Taller')
            d.objeto('o', 'Orden', 'orden')
            with d.mensaje('c', 'registrarOrden(datos)'):
                with d.mensaje('t', 'nueva(datos)', devuelve='orden'):
                    d.crea('o', 'create(total)')
            if baja:
                with d.mensaje('c', 'anularOrden(numero)'):
                    d.mensaje('t', 'buscarOrden(numero)', devuelve='orden')
                    d.mensaje('o', 'anular()')
        self.assertEqual(self.avisos(alta, 'Gestionar Ordenes'), [])
        self.assertTrue(any('anularOrden' in a for a in self.avisos(lambda d: alta(d, False), 'Gestionar Ordenes')))

    def test_iteracion(self):
        def todas(d, en='en'):
            d.objeto('t', 'Taller')
            d.objeto('o', 'Orden', 'orden')
            with d.mensaje('c', 'cobrarOrden(numero, medio)'):
                d.mensaje('t', 'ordenes()', devuelve='ordenes')
                with d.por_cada(f'orden {en} ordenes'):
                    d.mensaje('o', 'cobrar(medio, extra)')
                    d.mensaje('o', 'anular()', si='cobrada')
        self.assertEqual(self.avisos(todas), [])
        self.assertEqual([(m['tipo'], [t for _, t in m['partes']]) for m in self.d.marcos], [('loop', ['[hay más ordenes]'])])
        self.assertIn('loop [hay más ordenes] [cobrada] anular()', [m[2] for m in self.d.mensajes])
        self.assertEqual(self.avisos(lambda d: todas(d, 'in'), idioma='en'), [])
        self.assertEqual(self.d.marcos[0]['partes'][0][1], '[more ordenes]')

    def test_loop_de_un_solo_mensaje(self):
        self.assertEqual(self.avisos(lambda d: self.cobrar(d, dentro=lambda d: d.mensaje('o', 'anular()', por_cada='quedan intentos'))), [])
        m, = self.d.marcos
        self.assertEqual((m['tipo'], m['partes'][0][1]), ('loop', '[quedan intentos]'))
        self.assertEqual([' '.join(f['lineas']) for f in self.d.flechas[m['desde']:m['hasta']]], ['8: anular()', '9: ok'])     # con su respuesta
        self.assertFalse([t for f in self.d.flechas for t in f['lineas'] if '*' in t])

        def vacio(d):
            with d.por_cada('quedan intentos'):
                pass
        self.assertTrue(any('no tiene mensajes' in a for a in self.avisos(lambda d: self.cobrar(d, dentro=vacio))))

    def textos(self, *tipos):
        return [' '.join(f['lineas']) for f in self.d.flechas if f['tipo'] in tipos]

    def test_todo_numerado_y_con_vuelta(self):
        self.avisos(lambda d: self.cobrar(d, de_la_orden=lambda d: d.mensaje('o', 'calcular()', devuelve='monto'),
                                          dentro=lambda d: d.mensaje('o', 'anular()', si='pagada')))
        self.assertEqual([int(re.match(r'\d+', ' '.join(f['lineas']))[0]) for f in self.d.flechas], list(range(1, len(self.d.flechas) + 1)))
        self.assertEqual(self.textos('retorno'), ['3: Orden', '6: Recibo', '8: Recibo', '10: ok', '11: Recibo'])
        self.assertEqual(self.textos('crea', 'propio'), ['5: create()', '7: calcular()'])           # el de a si mismo no vuelve
        self.assertIn('9 [pagada]: anular()', self.textos('mensaje'))
        self.assertFalse([x for x in self.textos('mensaje', 'crea', 'propio', 'retorno') if ':=' in x])

    def test_retorno_de_varios_y_de_un_dato(self):
        def f(d):
            self.cobrar(d, dentro=lambda d: (d.mensaje('t', 'ordenes()', devuelve='ordenes'), d.mensaje('t', 'pocas()'), d.mensaje('t', 'cuantas()'),
                                             d.mensaje('t', 'cuantas()'), d.mensaje('o', 'anular()')))
        taller = self.CLASES['clases']['Taller'] + ['+ pocas(): Orden [0..10]', '+ cuantas(): Entero']
        self.assertEqual(self.avisos(f, clases={**self.CLASES['clases'], 'Taller': taller}), [])
        self.assertEqual([x.split(': ')[1] for x in self.textos('retorno')][3:-1], ['Orden [0..*]', 'Orden [0..10]', 'Entero', 'Entero', 'ok'])

    def test_asincrono(self):
        self.assertEqual(self.avisos(lambda d: self.cobrar(d, dentro=lambda d: d.mensaje('o', 'anular()', asincrono=True))), [])
        self.assertEqual(self.textos('asincrono'), ['8: anular()'])
        self.assertEqual(self.textos('retorno')[-2:], ['9: ok', '10: Recibo'])                       # tambien tiene respuesta
        self.assertTrue(any('no es una clase activa' in n for n in self.d.notas))
        self.assertTrue(any('no espera "orden2"' in a for a in self.avisos(
            lambda d: self.cobrar(d, dentro=lambda d: d.mensaje('t', 'buscarOrden(numero)', devuelve='orden2', asincrono=True)))))
        self.assertTrue(any('a si mismo no es asincrono' in a for a in self.avisos(
            lambda d: self.cobrar(d, de_la_orden=lambda d: d.mensaje('o', 'calcular()', asincrono=True)))))

    def test_objeto_activo(self):
        activo = lambda d: self.cobrar(d, dentro=lambda d: d.mensaje('o', 'anular()', asincrono=True))
        self.assertEqual(self.avisos(activo, activas=['Orden']), [])
        self.assertEqual(self.d.usa['activas'], ['Orden'])
        self.assertFalse([n for n in self.d.notas if 'activa' in n])

    def test_alt(self):
        def f(d, *ramas, despues=lambda: None):
            def dentro(d):
                with d.alt():
                    for condicion, mensajes in ramas:
                        with d.rama(condicion):
                            mensajes()
                despues()
            self.cobrar(d, dentro=dentro)
        anular, listar_todas = (lambda d: lambda: d.mensaje('o', 'anular()')), (lambda d: lambda: d.mensaje('t', 'ordenes()', devuelve='ordenes'))
        self.assertEqual(self.avisos(lambda d: f(d, ('vencida', anular(d)), ('al dia', listar_todas(d)))), [])
        self.assertEqual([t for _, t in self.d.marcos[0]['partes']], ['[vencida]', '[al dia]'])
        self.assertIn('alt [vencida] anular()', [m[2] for m in self.d.mensajes])
        self.assertTrue(any('dos ramas' in a for a in self.avisos(lambda d: f(d, ('vencida', anular(d))))))
        self.assertTrue(any('al menos un mensaje' in a for a in self.avisos(lambda d: f(d, ('vencida', anular(d)), ('al dia', lambda: None)))))
        self.assertTrue(any('adentro de un alt' in a for a in self.avisos(lambda d: self.cobrar(d, dentro=lambda d: d.rama('sola')))))
        # lo que se obtiene en una sola rama no se conoce despues; en todas, si
        recorrer = lambda d: lambda: d.mensaje('o', 'anular()', por_cada='orden en listado')
        listar = lambda d: lambda: d.mensaje('t', 'ordenes()', devuelve='listado')
        sin_relacion = [x for x in self.CLASES['relaciones'] if x != ['Controlador', 'Orden']]
        self.assertTrue(any('no conoce "listado"' in a for a in self.avisos(lambda d: f(d, ('a', listar(d)), ('b', anular(d)), despues=recorrer(d)), relaciones=sin_relacion)))
        self.assertEqual(self.avisos(lambda d: f(d, ('a', listar(d)), ('b', listar(d)), despues=recorrer(d)), relaciones=sin_relacion), [])

    def test_creado_en_pascal_case(self):
        c = json.loads(json.dumps(self.CLASES).replace('Recibo', 'recibo_de_pago'))
        def f(d):
            self.cobrar(d, trae='orden')
        d_objeto = secuencia.Secuencia.objeto
        try:
            secuencia.Secuencia.objeto = lambda s, k, clase, nombre='': d_objeto(s, k, clase.replace('Recibo', 'recibo_de_pago'), nombre)
            self.assertTrue(any('PascalCase' in a for a in self.avisos(f, **c)))
        finally:
            secuencia.Secuencia.objeto = d_objeto

    def test_objetos(self):
        self.assertTrue(any('no recibe' in a for a in self.avisos(lambda d: (self.cobrar(d), d.objeto('m', 'Efectivo')))))
        self.assertTrue(any('enumeracion' in a for a in self.avisos(lambda d: (self.cobrar(d), d.objeto('e', 'Estado')))))
        self.assertTrue(any('no esta en el diagrama' in a for a in self.avisos(lambda d: (self.cobrar(d), d.objeto('e', 'Otra')))))

    def test_resumen_de_clases_viejo(self):
        with self.assertRaises(SystemExit), tempfile.TemporaryDirectory() as t:
            f = Path(t) / 'c.resumen.json'
            f.write_text(json.dumps({k: v for k, v in self.CLASES.items() if k != 'relaciones'}), encoding='utf-8')
            secuencia.Secuencia('Cobrar Orden', f)


class Estados(unittest.TestCase):
    """Que el recorrido tenga sentido, y que coincida con el diagrama de clases si hay."""
    CLASES = {
        'diagrama': 'clases', 'avisos': [], 'casos': ['Pagar Turno'], 'gestionar': {}, 'pasos': {'Pagar Turno': ['elegirMedio']},
        'controladores': {'Controlador': ['pagarTurno', 'elegirMedio']}, 'relaciones': [], 'abstractas': [],
        'roles': {'EstadoTurno': 'enumeracion'}, 'hereda': [['TurnoUrgente', 'Turno']],
        'clases': {'Controlador': ['+ pagarTurno(nro)', '+ elegirMedio(medio: Medio)'], 'TurnoUrgente': [], 'Sala': ['- nro: Entero', '+ abrir()'],
                   'Turno': ['- estado: EstadoTurno', '+ confirmar(datos: Map<Texto, Texto>, hoy: Fecha)', '+ anular()', '+ duracion(): Entero'],
                   'EstadoTurno': ['Reservado', 'Confirmado', 'Anulado']},
    }

    def avisos(self, cambiar=lambda d: None, sujeto='Turno', de='objeto', con=True, nombres=('Reservado', 'Confirmado', 'Anulado'),
               eventos=('confirmar(datos, hoy)', 'anular()'), clases=None, si=None, idioma='es'):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / 'c.resumen.json'
            f.write_text(json.dumps({**self.CLASES, 'clases': {**self.CLASES['clases'], **(clases or {})}}), encoding='utf-8')
            self.d = d = estados.Estados(1100, 600, sujeto, de, f if con else None, idioma)
        d.inicio('I', 60, 225)
        for k, x, n in zip('RCA', (150, 500, 850), nombres):
            d.estado(k, x, 200, n)
        d.fin('F', 1060, 225)
        d.transicion('I', 'R')
        d.transicion('R', 'C', eventos[0], si)
        d.transicion('C', 'A', eventos[1])
        d.transicion('A', 'F')
        cambiar(d)
        return guardar(d)

    def dice(self, texto, *a, **k):
        av = self.avisos(*a, **k)
        self.assertTrue(any(texto in x for x in av), (texto, av))

    def test_bien(self):
        self.assertEqual(self.avisos(), [])
        self.assertEqual(self.d.notas, [])
        self.assertEqual(self.avisos(con=False, sujeto='Pedido', nombres=('Nuevo', 'Listo', 'Cerrado'), eventos=('preparar', 'cerrar')), [])

    def test_recorrido(self):
        self.dice('no se llega nunca', lambda d: d.estado('X', 150, 400, 'Vencido'), con=False)
        self.dice('repetido', lambda d: d.estado('X', 150, 400, 'reservado'), con=False)
        self.dice('falta el evento', lambda d: d.transicion('A', 'C', camino=[('abajo', 910), (None, 300), ('abajo', 560)]), con=False)
        self.dice('del fin no sale', lambda d: d.transicion('F', 'R', 'volver', camino=[('abajo', 0), (None, 400), ('abajo', 210)]), con=False)
        self.dice('un inicio', lambda d: d.inicio('J', 60, 400), con=False)
        self.dice('una sola transicion', lambda d: d.transicion('I', 'C', camino=[('abajo', 0), (None, 330), ('abajo', 560)]), con=False)
        self.assertEqual(self.avisos(lambda d: d.estado('X', 150, 400, 'Vencido') or d.transicion('R', 'X', 'vencer'), con=False), [])
        self.assertTrue(any('de Vencido no se sale' in n for n in self.d.notas))

    def test_mismo_evento_a_dos_lugares(self):
        def otra(si):
            return lambda d: d.transicion('R', 'A', 'confirmar', si, camino=[('abajo', 210), (None, 330), ('abajo', 910)])
        ev = ('confirmar', 'anular')
        self.dice('condicion distinta', otra(None), con=False, eventos=ev)
        self.dice('condicion distinta', otra('hay lugar'), con=False, eventos=ev)                      # la otra no tiene
        self.dice('condicion distinta', otra('hay lugar'), con=False, eventos=ev, si='hay lugar')
        self.assertEqual(self.avisos(otra('no hay lugar'), con=False, eventos=ev, si='hay lugar'), [])

    def test_compuesto(self):
        def dibujar(sale=True, llega=False, adentro=False, nombre='Vigente'):
            def f(d):
                d.compuesto('V', 130, 340, 520, 160, nombre)
                d.estado('X', 220, 420, 'Primero')
                d.estado('Y', 500, 420, 'Segundo')
                d.transicion('X', 'Y', 'seguir')
                if sale:
                    d.transicion('V', 'A', 'cortar', camino=[('der', 445), ('abajo', 910)])
                if adentro:
                    d.inicio('J', 170, 445)
                    d.transicion('J', 'X')
                d.transicion('R', 'V' if llega else 'X', 'entrar', camino=[('abajo', 250), ('arriba', 250)], en=(260, 300, 'start'))
            return f
        self.assertEqual(self.avisos(dibujar(), con=False), [])
        self.assertEqual(self.d.resumen()['compuestos'], {'Vigente': ['Primero', 'Segundo']})
        self.assertFalse([n for n in self.d.notas if 'no se sale' in n])                               # Segundo sale por el borde
        self.assertEqual(self.avisos(dibujar(llega=True, adentro=True), con=False), [])
        self.dice('en que estado entra', dibujar(llega=True), con=False)
        self.dice('no sale ninguna transicion de su borde', dibujar(sale=False), con=False)
        self.dice('va como estado', dibujar(nombre='Anulado'))

    def test_con_clases(self):
        self.dice('no es un valor de EstadoTurno', nombres=('Reservada', 'Confirmado', 'Anulado'))
        self.dice('"Ausente" es un valor', clases={'EstadoTurno': ['Reservado', 'Confirmado', 'Anulado', 'Ausente']})
        self.dice('los parametros son (datos, hoy)', eventos=('confirmar(hoy)', 'anular()'))
        self.dice('no tiene "borrar"', eventos=('confirmar(datos, hoy)', 'borrar()'))
        self.dice('va como metodo', eventos=('confirmar turno', 'anular()'))
        self.dice('no es una clase', sujeto='Pedido')
        self.dice('no es una clase', sujeto='EstadoTurno')
        self.avisos(clases={'Turno': self.CLASES['clases']['Turno'] + ['+ suspender()']})
        self.assertTrue(any('suspender' in n for n in self.d.notas))
        self.avisos(sujeto='Sala', eventos=('abrir()', 'cuando hay sol'))
        self.assertTrue(any('no tiene un atributo con su estado' in n for n in self.d.notas))

    def test_heredado_y_tiempo(self):
        self.assertEqual(self.avisos(sujeto='TurnoUrgente'), [])
        self.assertEqual(self.d.usa['hereda'], [['TurnoUrgente', 'Turno']])
        self.assertEqual(self.avisos(eventos=('confirmar(datos, hoy)', 'después de 48 horas')), [])
        self.assertEqual(self.avisos(eventos=('confirmar(datos, hoy)', 'after 48 hours'), idioma='en'), [])

    def test_de_un_caso_de_uso(self):
        k = {'de': 'caso', 'nombres': ('Eligiendo', 'Pagando', 'Pagado')}
        self.assertEqual(self.avisos(sujeto='Pagar Turno', eventos=('pagarTurno(nro)', 'elegirMedio(medio)'), **k), [])
        self.dice('letra por letra', sujeto='Pagar turno', eventos=('pagarTurno(nro)', 'elegirMedio(medio)'), **k)
        self.dice('ningun controlador', sujeto='Pagar Turno', eventos=('pagarTurno(nro)', 'anular()'), **k)

    def test_nombres_que_parecen_acciones(self):
        self.avisos(con=False, nombres=('Registrar', 'DisponibleParaRetirar', 'En curso'))
        self.assertEqual(len([n for n in self.d.notas if 'parece una accion' in n]), 1)

    def test_dibujo(self):
        self.dice('cruza', lambda d: d.transicion('R', 'A', 'saltar', camino=[('der', 215), ('izq', 215)]), con=False)
        self.dice('pisa', lambda d: d.transicion('R', 'R', 'corregir', en=(210, 225, 'middle')), con=False)
        self.dice('se pisan', lambda d: d.estado('X', 200, 220, 'Encima'), con=False)
        self.dice('no toca bien', lambda d: d.transicion('R', 'A', 'saltar', camino=[('abajo', 152), (None, 330), ('abajo', 910)]), con=False)
        def bucle(lado):
            def f(d):
                d.estado('X', 500, 420, 'Suelto')
                d.transicion('C', 'X', 'ir', camino=[('abajo', 520), ('arriba', 520)])
                d.transicion('X', 'X', 'corregir', camino=lado)
                d.transicion('X', 'A', 'salir', camino=[('der', 455), ('abajo', 910)])
            return f
        for lado in ('izq', 'abajo'):
            self.assertEqual(self.avisos(bucle(lado), con=False), [], lado)
        self.avisos(bucle('der'), con=False)
        self.assertTrue(any('se cruzan' in n for n in self.d.notas))


class LoopYAsincronos(unittest.TestCase):
    """Controlar Vencimientos, del Instituto: loop anidados y avisos asincronos."""
    def test_controlar_vencimientos(self):
        leer = lambda f: json.loads(f.read_text(encoding='utf-8'))
        c = leer(CLASES / 'assets' / 'ejemplo-base.resumen.json')
        c['activas'] = ['ServicioNotificaciones']
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / 'c.resumen.json').write_text(json.dumps(c), encoding='utf-8')
            r = correr('secuencia_vencimientos.py', Path(t) / 's.png', Path(t) / 'c.resumen.json', cwd=RAIZ / 'pruebas' / 'instituto')
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn('NOTA', r.stdout)
            s = leer(Path(t) / 's.resumen.json')
        self.assertIn('loop [hay más socios] loop [hay más prestamos] [vencido] avisarPrestamoVencido(socio, prestamo)', [m[2] for m in s['mensajes']])
        d = sistema.preparar_dcu(leer(CASOS / 'assets' / 'ejemplo-base.resumen.json'))
        self.assertEqual(sistema.comparar(d, sistema.preparar_clases(c), (), [s]), [])
        c['activas'] = []
        self.assertTrue(any('activa en uno solo' in a for a in sistema.comparar(d, sistema.preparar_clases(c), (), [s])))


class PatronState(unittest.TestCase):
    """El mismo cambio de estado en clases, estados y secuencia. El sistema es el de pruebas/cerrajeria."""
    CARPETA = RAIZ / 'pruebas' / 'cerrajeria'

    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory()
        t = Path(cls.t.name)
        for args in (('clases.py', t / 'clases.png'), ('secuencia_trabajo.py', t / 's1.png', t / 'clases.resumen.json'),
                     ('secuencia_recepcion.py', t / 's2.png', t / 'clases.resumen.json')):
            r = correr(*args, cwd=cls.CARPETA)
            assert r.returncode == 0, r.stdout + r.stderr
        r = correr('ejemplos_cerrajeria.py', t, cwd=ESTADOS / 'scripts')
        assert r.returncode == 0 and 'NOTA' not in r.stdout, r.stdout + r.stderr
        leer = lambda n: json.loads((t / f'{n}.resumen.json').read_text(encoding='utf-8'))
        cls.base = {'c': leer('clases'), 's1': leer('s1'), 's2': leer('s2'), 'e1': leer('ejemplo-trabajo'), 'e2': leer('ejemplo-orden-de-compra')}

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def avisos(self, cambiar=lambda j: None):
        j = json.loads(json.dumps(self.base))
        cambiar(j)
        return sistema.comparar(None, sistema.preparar_clases(j['c']), (), [j['s1'], j['s2']], [j['e1'], j['e2']])

    def test_consistente(self):
        self.assertEqual(self.avisos(), [])
        self.assertEqual(self.base['e1']['usa']['base'], 'EstadoTrabajo')
        self.assertEqual(self.base['e2']['usa']['enumeracion'], 'EstadoOrden')

    def test_ejemplo_al_dia(self):
        self.assertEqual(json.loads((ESTADOS / 'assets/ejemplo-clases-cerrajeria.json').read_text(encoding='utf-8')), self.base['c'])
        for n in ('ejemplo-trabajo.png', 'ejemplo-orden-de-compra.png'):
            self.assertTrue((ESTADOS / 'assets' / n).exists(), n)

    def test_un_cambio_en_uno_solo(self):
        def mensaje(viejo, nuevo):
            def f(j):
                i = j['s1']['mensajes'].index(viejo)
                j['s1']['mensajes'][i] = nuevo
            return f
        def transicion(viejo, nuevo):
            def f(j):
                j['e1']['transiciones'][j['e1']['transiciones'].index(viejo)] = nuevo
            return f
        casos = {
            'subclase nueva': lambda j: (j['c']['clases'].update(Suspendido=[]), j['c']['hereda'].append(['Suspendido', 'EstadoTrabajo'])),
            'subclase que se quito': lambda j: (j['c']['clases'].pop('Listo'), j['c']['hereda'].remove(['Listo', 'SinEntregar'])),
            'agrupacion que se quito': lambda j: j['c']['abstractas'].remove('SinEntregar'),
            'redefinicion que se quito': lambda j: j['c']['clases']['Entregado'].clear(),
            'secuencia que crea otro estado': mensaje(['pendiente : Pendiente', 'entregado : Entregado', 'create()'], ['pendiente : Pendiente', 'cancelado : Cancelado', 'create()']),
            'secuencia en un estado que no lo acepta': mensaje(['trabajo : Trabajo', 'pendiente : Pendiente', 'entregar(trabajo)'],
                                                              ['trabajo : Trabajo', 'cancelado : Cancelado', 'entregar(trabajo)']),
            'secuencia con otro estado inicial': mensaje(['trabajo : Trabajo', 'pendiente : Pendiente', 'create()'], ['trabajo : Trabajo', 'listo : Listo', 'create()']),
            'transicion a otro estado': transicion(['SinEntregar', 'Entregado', 'entregar() / descontarProductos()'], ['SinEntregar', 'Listo', 'entregar() / descontarProductos()']),
        }
        for n, f in casos.items():
            self.assertTrue(self.avisos(f), n)

    def estados(self, cambiar=lambda c: None, evento='empezar()', accion='descontarProductos()', compuesto='SinEntregar'):
        c = json.loads(json.dumps(self.base['c']))
        cambiar(c)
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / 'c.resumen.json'
            f.write_text(json.dumps(c), encoding='utf-8')
            self.d = d = estados.Estados(1310, 460, 'Trabajo', clases=f)
        d.inicio('I', 45, 185)
        d.compuesto('SE', 100, 90, 690, 150, compuesto)
        for k, x, y, n in (('PE', 130, 160, 'Pendiente'), ('EC', 385, 160, 'EnCurso'), ('LI', 640, 160, 'Listo'), ('EN', 1110, 160, 'Entregado'), ('CA', 385, 370, 'Cancelado')):
            d.estado(k, x, y, n)
        d.transicion('I', 'PE')
        for k, x, e in (('PE', 190, 'dejarPendiente()'), ('EC', 425, evento), ('LI', 680, 'terminar()')):
            d.transicion('SE', k, e, camino=[('abajo', x), ('abajo', x)])
        d.transicion('SE', 'EN', 'entregar()', accion=accion)
        d.transicion('SE', 'CA', 'cancelar()')
        d.transicion('EN', 'CA', 'cancelar()', camino=[('abajo', 1170), ('der', 395)])
        return guardar(d)

    def test_el_script_de_estados(self):
        self.assertEqual(self.estados(), [])
        for dice, k in (('no redefine "empezar"', {'cambiar': lambda c: c['clases']['SinEntregar'].clear()}),
                        ('no tiene "empezar"', {'cambiar': lambda c: c['clases']['EstadoTrabajo'].remove('+ empezar(trabajo): EstadoTrabajo')}),
                        ('no esta como estado', {'cambiar': lambda c: (c['clases'].update(Suspendido=[]), c['hereda'].append(['Suspendido', 'EstadoTrabajo']))}),
                        ('no es una subclase abstracta', {'compuesto': 'Abierto'}),
                        ('dos veces', {'cambiar': lambda c: (c['clases']['Trabajo'].append('- estado: EstadoOrden'))}),
                        ('va como metodo', {'evento': 'empezar trabajo'}),
                        ('ninguna clase tiene "bajarStock()"', {'accion': 'bajarStock()'}),
                        ('ninguna clase tiene "descontarProductos(cantidad)"', {'accion': 'descontarProductos(cantidad)'})):
            av = self.estados(**k)
            self.assertTrue(any(dice in a for a in av), (dice, av))
        self.assertEqual(self.estados(lambda c: c['clases']['Listo'].append('+ empezar(trabajo): EstadoTrabajo')), [])
        self.assertTrue(any('Listo redefine "empezar"' in n for n in self.d.notas))

    def test_a_si_mismo_en_un_compuesto(self):
        """Va escrito adentro, sin flecha: no pide un inicio ni cuenta como una salida."""
        d = estados.Estados(900, 460, 'Trabajo')
        d.inicio('I', 45, 215)
        d.compuesto('SE', 100, 90, 690, 200, 'SinEntregar')
        d.estado('PE', 130, 190, 'Pendiente')
        d.estado('LI', 640, 190, 'Listo')
        d.transicion('I', 'PE')
        d.transicion('PE', 'LI', 'terminar trabajo')
        d.transicion('SE', 'SE', 'cobrar trabajo')
        self.assertEqual([a for a in guardar(d) if 'no sale ninguna transicion' not in a], [])
        self.assertTrue(any('no sale ninguna transicion' in a for a in d.avisos))
        self.assertEqual(d.trans[-1]['pts'], [])
        self.assertIn(['SinEntregar', 'SinEntregar', 'cobrar trabajo'], d.resumen()['transiciones'])


class Controles(unittest.TestCase):
    """Los validadores y los ejemplos de referencia dan OK."""
    def test_validadores(self):
        carpetas = sorted(p.parent for p in SKILLS.glob('*/SKILL.md'))
        for args in ((SKILLS / 'creacion-de-skills/scripts/validar_skill.py', *carpetas),
                     (CONSISTENCIA / 'scripts/verificar_skills.py',)):
            r = correr(*args)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_ejemplos_al_dia(self):
        for d in (SECUENCIA, ESTADOS):
            self.assertEqual((d / 'assets/ejemplo-clases.json').read_text(encoding='utf-8'),
                             (CLASES / 'assets/ejemplo-base.resumen.json').read_text(encoding='utf-8'), f'{d.name} usa un diagrama de clases viejo')
        for d in (CLASES, CASOS, SECUENCIA, ESTADOS):
            with tempfile.TemporaryDirectory() as t:
                r = correr('ejemplo_base.py', Path(t) / 'e.png', cwd=d / 'scripts')
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual((Path(t) / 'e.resumen.json').read_text(encoding='utf-8'),
                                 (d / 'assets/ejemplo-base.resumen.json').read_text(encoding='utf-8'), d.name)

    def test_readme_nombra_todas_las_skills(self):
        t = (RAIZ / 'README.md').read_text(encoding='utf-8')
        reales = {p.parent.name for p in SKILLS.glob('*/SKILL.md')}
        self.assertEqual(set(re.findall(r'^#### ([\w-]+)$', t, re.M)), reales)
        self.assertEqual(set(re.findall(r'\]\(#([\w-]+)\)', t)) & reales, reales)
        for r in re.findall(r'\]\((?!#|http)([^)]+)\)', t):
            self.assertTrue((RAIZ / r).exists(), r)


if __name__ == '__main__':
    unittest.main()
