# Scripts y MCP

## Cuándo incluir un script

Cuando la operación da siempre el mismo resultado, es frágil o se repetiría en cada uso. Es más confiable que código generado en el momento, y sólo ocupa contexto lo que imprime.

## Cómo escribirlo

- **Resuelve los errores, no los deja pasar.** Si falta un archivo o un permiso, dice cuál y qué hacer.
- **Mensajes específicos:** "Falta el campo fecha. Hay: nombre, total", no "Datos inválidos". Con eso Claude puede corregir solo.
- **Sin valores mágicos.** Toda constante lleva el motivo de su valor.
- **Documentado:** al principio, qué hace y cómo se usa.
- **Seguro:** sin credenciales, y sin nada que la descripción de la skill no anticipe.

## Cómo nombrarlo en SKILL.md

- **Decir si se ejecuta o se lee:** "Ejecutar `scripts/extraer.py`" no es lo mismo que "Ver `scripts/extraer.py` para entender el algoritmo".
- **Listar las dependencias con su instalación**, por ejemplo `pip install pypdf`. No darlas por instaladas: hay entornos sin acceso a internet, como la API de Claude.

## Operaciones riesgosas

Si modifica muchas cosas, borra algo o es difícil de deshacer:

1. Claude escribe un **plan** en un archivo, por ejemplo `cambios.json`.
2. Un script **valida el plan** antes de tocar nada.
3. Recién entonces se **ejecuta** y se **verifica** el resultado.

## Resultados visuales

Si la entrada o la salida se puede ver, convertirla en imagen y pedirle a Claude que la mire. Un script no nota que algo quedó desprolijo.

## MCP

- **Nombre completo de cada tool**, `Servidor:tool`, por ejemplo `GitHub:create_issue`. Sin el servidor, Claude puede no encontrarla.
- La skill aporta **cómo usar** las tools: en qué orden, qué dato pasa de una a otra y qué validar entre pasos.
- Decir qué hacer si el servidor no está conectado o una llamada falla.
- Si falla, probar la tool sin la skill para saber de cuál de las dos es el problema.
