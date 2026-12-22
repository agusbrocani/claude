# consistencia-de-diagramas

Lleva cada cambio de un diagrama, o de la skill que lo hace, a todos los relacionados.

## Cómo pedirla

Se activa después de crear o modificar un diagrama, si hay otro del mismo sistema. Como eso depende de que Claude la reconozca, no está garantizado: también se puede pedir.

- "Verificá la consistencia"
- "Cambiá el actor Encargado por Administrador"
- "Quiero que la especificación lleve un campo nuevo. ¿Afecta a las demás skills?"

## Qué necesita y qué entrega

| Necesita | Entrega |
| --- | --- |
| Los diagramas y especificaciones que existan. Puede faltar cualquiera | Los demás actualizados, y qué cambió en cada uno |

## Qué detecta

| Cambio | Lo detecta el script |
| --- | --- |
| Actor, caso de uso, include, extend o sistema externo agregado, quitado o renombrado | Sí |
| Método de un controlador sin caso de uso, o al revés | Sí |
| Precondiciones que no son inmediatas, o circulares | Sí |
| Un nombre viejo que quedó en algún lado | Sí, con `--viejo` |
| Una operación de un ABM, un dato nuevo en un paso, una postcondición nueva | No: Claude lo revisa leyendo |

## Reglas principales

| Regla | Por qué |
| --- | --- |
| Es la única que conoce a las demás | Así cada una se puede cambiar sin efectos en las otras |
| Corrige lo que se desprende del cambio y pregunta lo demás | Si un caso nuevo es precondición de otro lo decide una persona |
| No crea los diagramas que faltan | Revisa lo que hay |

## Usarla a mano

```
python scripts/verificar_sistema.py carpeta-con-los-resumenes
python scripts/verificar_sistema.py carpeta --viejo "Encargado"
python scripts/verificar_skills.py
```

## Archivos

| Archivo | Qué es |
| --- | --- |
| `SKILL.md` | Pasos para un diagrama y para una skill |
| `references/correspondencias.md` | Qué corresponde a qué, y qué revisar ante cada cambio |
| `references/resumenes.md` | Qué trae el resumen de cada diagrama |
| `references/estructura-de-skills.md` | Cómo tienen que ser las skills del grupo |
| `scripts/verificar_sistema.py` | Compara los diagramas de un sistema |
| `scripts/verificar_skills.py` | Compara las skills del grupo |
