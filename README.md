# Automatización Eloqua - Gestión de Carpetas

Sistema automatizado para crear y organizar carpetas en Eloqua.

## ¿Qué hace este sistema?

Este sistema automatiza la creación y organización de carpetas en Eloqua. Puede ejecutar diferentes módulos según lo que necesites:

- **Módulo 1**: Crea carpetas copiando el listado de elementos existentes
- **Módulo 2**: Crea carpetas organizadas por meses (enero a diciembre)

## Instalación

### Paso 1: Instalar Python

Asegúrate de tener Python 3.12 instalado en tu computadora.

### Paso 2: Instalar las dependencias

Abre una terminal (PowerShell o CMD) en la carpeta del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

### Paso 3: Configurar tus credenciales

1. Abre el archivo `.env` con un editor de texto (Notepad, Visual Studio Code, etc.)
2. Edita las siguientes líneas con tus datos:

```
ELOQUA_SITENAME=TU_SITENAME
ELOQUA_USERNAME=TU_USUARIO
ELOQUA_PASSWORD=TU_CONTRASEÑA
```

3. Guarda el archivo

## Configuración

### Archivo .env

El archivo `.env` contiene todas las configuraciones. Las más importantes son:

#### Credenciales (OBLIGATORIO)
```
ELOQUA_SITENAME=tu_sitename
ELOQUA_USERNAME=tu_usuario
ELOQUA_PASSWORD=tu_contraseña
```

#### Módulo a ejecutar
```
MODULO=1
```
- `MODULO=1` → Ejecuta el módulo 1 (creación por copia del listado)
- `MODULO=2` → Ejecuta el módulo 2 (creación por meses)
- Si no pones nada o pones `MODULO=`, no se ejecutará ningún módulo

#### Texto de búsqueda
```
CAMPAIGNS_SEARCH_TEXT=02 | Educación Ejecutiva
```
Este es el nombre de la carpeta que el sistema buscará y abrirá.

#### Nombre de carpeta a crear (solo Módulo 1)
```
NEW_FOLDER_NAME=test
```
Este es el nombre de la carpeta que se creará en el Módulo 1.

## Cómo usar

### Ejecutar el sistema

1. Abre una terminal (PowerShell o CMD) en la carpeta del proyecto
2. Ejecuta el siguiente comando:

```bash
python main.py
```

3. El sistema abrirá automáticamente el navegador Chrome
4. Verás en la pantalla todos los pasos que está realizando
5. Al finalizar, el navegador se cerrará automáticamente

### ¿Qué hace cada módulo?

#### Módulo 1: Creación por copia del listado

1. Busca la carpeta especificada en `CAMPAIGNS_SEARCH_TEXT`
2. Crea una nueva carpeta con el nombre de `NEW_FOLDER_NAME`
3. Lee todos los elementos dentro de la carpeta encontrada
4. Entra a la nueva carpeta creada
5. Crea subcarpetas para cada elemento encontrado (excepto la carpeta principal)

#### Módulo 2: Creación por meses

1. Busca la carpeta especificada en `CAMPAIGNS_SEARCH_TEXT`
2. Si hay varias carpetas con el mismo nombre, elige la más reciente (por fecha de creación)
3. Entra a esa carpeta
4. Crea 13 subcarpetas:
   - 00 | Portafolio
   - 01 | Enero
   - 02 | Febrero
   - 03 | Marzo
   - 04 | Abril
   - 05 | Mayo
   - 06 | Junio
   - 07 | Julio
   - 08 | Agosto
   - 09 | Septiembre
   - 10 | Octubre
   - 11 | Noviembre
   - 12 | Diciembre

## Solución de problemas

### El navegador no se abre

- Verifica que tengas Chrome instalado
- Verifica que tengas Python 3.12 instalado

### Error de credenciales

- Revisa que el archivo `.env` tenga las credenciales correctas
- Asegúrate de que no haya espacios extra antes o después de los valores

### No encuentra la carpeta

- Verifica que el texto en `CAMPAIGNS_SEARCH_TEXT` sea exactamente igual al nombre de la carpeta en Eloqua
- Asegúrate de estar conectado a internet

### El módulo no se ejecuta

- Verifica que `MODULO=1` o `MODULO=2` esté en el archivo `.env`
- Asegúrate de que no haya espacios alrededor del signo `=`

## Notas importantes

- ⚠️ **NUNCA** compartas el archivo `.env` con otras personas (contiene tus credenciales)
- ⚠️ El sistema necesita que Chrome esté instalado
- ⚠️ El sistema necesita conexión a internet para funcionar
- ✅ Todos los pasos se muestran en la pantalla mientras el sistema trabaja
- ✅ Si algo falla, revisa los mensajes en la pantalla para ver qué pasó
