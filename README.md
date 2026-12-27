# Steam Group Server Filter · 1.0.0

SGSF aplica filtros por IP a tu cliente de Left 4 Dead 2 al iniciar. No altera el menú ni las configuraciones de servidores remotos.

[Ver el complemento en Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3864143029) · [Instrucciones de Workshop en BBCode](docs/ES.txt)

## Instalación

Steam descarga el paquete al suscribirte. En Windows, el juego puede leer `autoexec.cfg` antes de que Workshop cargue el VPK. Para que las reglas estén disponibles al inicio, elige **una sola** de las siguientes opciones.

1. Suscríbete en Workshop, abre L4D2 y espera a que termine la descarga. Desmarca la entrada de Workshop de SGSF en **Complementos** para evitar que se carguen dos copias y cierra el juego.
2. En la biblioteca de Steam, abre **Left 4 Dead 2 → Administrar → Explorar archivos locales**. Entra en `left4dead2/addons/` y comprueba que exista `workshop/3864143029.vpk`.
3. Copia el VPK o crea un enlace simbólico. Después, configura el arranque del cliente.

### Opción A · Copia local

Copia `workshop/3864143029.vpk` a `addons/`, un nivel por encima de `workshop/`. Repite la copia cuando Workshop descargue una nueva versión. Si compilas el proyecto, puedes usar directamente `dist/steam_group_server_filter.vpk` como única copia local.

### Opción B · Enlace simbólico

Mantén la suscripción y conserva el VPK en `addons/workshop/`. Retira cualquier copia manual de SGSF antes de crear el enlace. Desde la carpeta `left4dead2/addons/`, ejecuta solo el comando de tu terminal. En Windows, abre CMD o PowerShell como administrador y vuelve a entrar en esa carpeta.

**Windows · CMD**

```bat
mklink sgsf.vpk workshop\3864143029.vpk
```

**Windows · PowerShell**

```powershell
New-Item -ItemType SymbolicLink -Path sgsf.vpk -Target "$PWD\workshop\3864143029.vpk"
```

**Linux**

```sh
ln -s workshop/3864143029.vpk sgsf.vpk
```

El enlace apunta al archivo que actualiza Workshop. Reinicia el juego después de cada actualización. Se comprobó la lectura del enlace en Linux y con la biblioteca de Windows bajo Proton. El arranque en Windows nativo sigue pendiente de verificación.

### Activación y comprobación

Conserva la configuración de tu cliente y añade una sola vez esta línea a `Left 4 Dead 2/left4dead2/cfg/autoexec.cfg`.

```cfg
Test_StartScript sgsf_rules.txt
```

Abre L4D2 y comprueba que la entrada local esté habilitada. Si cambias su estado, reinicia el juego. Escribe `sgsf_list` en la consola del menú principal para verificar las nueve IP de la versión 1.0.0. Las reglas residen en `testscripts/sgsf_rules.txt` dentro del VPK. Usa esta instrucción de arranque solo con complementos de confianza.

## Uso

- `sgsf_list` y `sgsf_lista` muestran todos los filtros del motor.
- `sgsf_es`, `sgsf_en` y `sgsf_ptbr` seleccionan la ayuda en español, inglés o portugués de Brasil para la sesión. Comienza en inglés.
- `sgsf_help`, `sgsf_ayuda` y `sgsf_ajuda` muestran la ayuda. `sgsf_lang` enumera los selectores.
- Para gestionar reglas de la sesión usa `addip 0 IP` y `removeip IP` con una IPv4 sin puerto. Evita los octetos cero, que pueden actuar como comodines.

Cada regla afecta a todos los puertos de la IP, incluidos posibles servidores ajenos que compartan alojamiento. Las entradas en caché pueden tardar en desaparecer. El addon no ejecuta `writeip`, no modifica `cc_lang` ni guarda preferencias. El motor indica «permanent» porque no hay un límite de minutos. El autoexec vuelve a cargar las reglas en cada inicio.

Para desactivar el filtro, quita o comenta la línea y reinicia el juego. Para desinstalarlo, retira también la copia local o el enlace simbólico y cancela la suscripción en Workshop.

## Compilación y pruebas

En Linux o WSL necesitas GNU Make y Python 3.10 o superior con `venv`. Para generar el VPK, ejecuta este comando desde la raíz del repositorio.

```sh
make
```

La primera ejecución crea `.venv/` e instala las dependencias de `requirements.txt`. Las siguientes reutilizan el entorno. El paquete queda en `dist/steam_group_server_filter.vpk` y el informe en `dist/sgsf_evidencia.json`. No se necesitan archivos del juego para compilar.

- `make vpk` y `make build` generan los mismos archivos que `make`.
- `make test` genera el paquete y ejecuta las pruebas.
- `make clean` elimina los dos archivos generados y conserva el entorno virtual.

También puedes ejecutar los pasos manualmente con Python.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python test.py
```

Actualiza la lista y la evidencia de cada dirección en `servers.json` antes de compilar. Los resultados quedan en `dist/`. Revisa la descripción de Workshop antes de publicar. El generador limita el tamaño de las reglas y rechaza duplicados, puertos y direcciones con octetos cero. Las pruebas locales comprueban el contenido del paquete y simulan dos cargas. Para comprobar la instalación real, consulta `listip` al iniciar y verifica que los comandos de ayuda funcionen.

La compilación de la versión 1.0.0 genera un VPK de 1175 bytes. Su SHA-256 es `b0bb4464e418af1d7db1f6fbba841504cc681e9e15da19041fbb381ec5c07f0b`.

## Comunidades

Cada entrada de `comunidades` en `servers.json` agrupa servidores por comunidad. Indica el nombre, las fuentes, el ID de Steam de la comunidad si se conoce o `null` si no se ha comprobado, y la lista de servidores con nombre, IP y puerto. El interruptor `activa` se aplica al compilar. Si vale `false`, se omite ese grupo. El motor recibe una única regla por IP de los grupos activos. Desactivar un grupo no desbloquea una IP compartida con otro grupo activo. Solo las IP se usan para filtrar. Los nombres e IDs nunca se ejecutan.
