# Automatización Eloqua - Gestión de Carpetas

Sistema automatizado para crear y organizar carpetas en Eloqua.

## ¿Qué hace este sistema?

Este sistema automatiza la creación y organización de carpetas en Eloqua. Puede trabajar en diferentes secciones de Eloqua y ejecutar diferentes módulos según lo que necesites:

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

#### Ruta de navegación
```
NAVIGATION_ROUTE=CAMPAIGNS
```
- `NAVIGATION_ROUTE=CAMPAIGNS` → Trabaja en la sección de Campaigns (Campañas)
- `NAVIGATION_ROUTE=SHARE_LIST` → Trabaja en la sección de Share List (Listas de Compartidas)
- Si no pones nada, por defecto usará `CAMPAIGNS`

#### Módulo a ejecutar
```
MODULO=1
```
- `MODULO=1` → Ejecuta el módulo 1 (creación por copia del listado)
- `MODULO=2` → Ejecuta el módulo 2 (creación por meses)
- Si no pones nada o pones `MODULO=`, no se ejecutará ningún módulo

**Nota importante**: Los módulos funcionan tanto en `CAMPAIGNS` como en `SHARE_LIST`. Solo cambia la sección donde se ejecutan.

#### Texto de búsqueda
```
CAMPAIGNS_SEARCH_TEXT=02 | Educación Ejecutiva
```
Este es el nombre de la carpeta que el sistema buscará y abrirá en la sección configurada.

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

1. Busca la carpeta especificada en `CAMPAIGNS_SEARCH_TEXT` en la sección configurada
2. Crea una nueva carpeta con el nombre de `NEW_FOLDER_NAME`
3. Lee todos los elementos dentro de la carpeta encontrada
4. Entra a la nueva carpeta creada
5. Crea subcarpetas para cada elemento encontrado (excepto la carpeta principal)

**Ejemplo**: Si la carpeta tiene 10 elementos, creará 10 subcarpetas con esos nombres.

#### Módulo 2: Creación por meses

1. Busca la carpeta especificada en `CAMPAIGNS_SEARCH_TEXT` en la sección configurada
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

**Ejemplo de uso**: Organizar carpetas por meses del año dentro de una carpeta principal.

## Ejemplos de configuración

### Ejemplo 1: Trabajar en Campaigns con Módulo 1
```env
NAVIGATION_ROUTE=CAMPAIGNS
MODULO=1
CAMPAIGNS_SEARCH_TEXT=02 | Educación Ejecutiva
NEW_FOLDER_NAME=2026
```

### Ejemplo 2: Trabajar en Share List con Módulo 2
```env
NAVIGATION_ROUTE=SHARE_LIST
MODULO=2
CAMPAIGNS_SEARCH_TEXT=Lista de Contactos Principal
```

### Ejemplo 3: Solo navegar sin ejecutar módulos
```env
NAVIGATION_ROUTE=CAMPAIGNS
# MODULO no está definido o está vacío
```

## Solución de problemas

### El navegador no se abre

- Verifica que tengas Chrome instalado
- Verifica que tengas Python 3.12 instalado

### Error de credenciales

- Revisa que el archivo `.env` tenga las credenciales correctas
- Asegúrate de que no haya espacios extra antes o después de los valores
- Verifica que no haya caracteres especiales mal escritos

### No encuentra la carpeta

- Verifica que el texto en `CAMPAIGNS_SEARCH_TEXT` sea exactamente igual al nombre de la carpeta en Eloqua
- Asegúrate de estar conectado a internet
- Verifica que la ruta de navegación (`NAVIGATION_ROUTE`) sea correcta para la sección donde está la carpeta

### El módulo no se ejecuta

- Verifica que `MODULO=1` o `MODULO=2` esté en el archivo `.env`
- Asegúrate de que no haya espacios alrededor del signo `=`
- Verifica que el módulo se haya configurado correctamente después de encontrar la carpeta

### Error al crear carpetas

- Si trabajas en `SHARE_LIST`, el sistema usa selectores específicos para esa sección
- Si trabajas en `CAMPAIGNS`, el sistema usa los selectores originales
- Verifica que tengas permisos para crear carpetas en la sección donde estás trabajando

## Notas importantes

- ⚠️ **NUNCA** compartas el archivo `.env` con otras personas (contiene tus credenciales)
- ⚠️ El sistema necesita que Chrome esté instalado
- ⚠️ El sistema necesita conexión a internet para funcionar
- ✅ Todos los pasos se muestran en la pantalla mientras el sistema trabaja
- ✅ Si algo falla, revisa los mensajes en la pantalla para ver qué pasó
- ✅ Los módulos funcionan tanto en Campaigns como en Share List
- ✅ El sistema detecta automáticamente la sección configurada y usa los selectores correctos
