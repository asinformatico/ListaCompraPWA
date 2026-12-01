# Compra — PWA de lista de la compra para Mercadona

Aplicación web progresiva (PWA) local-first. No necesita cuenta, backend, Node.js ni servicios propios. Lista, presupuesto, catálogo importado e historial se almacenan en IndexedDB en el navegador.

## Funciones

- PWA instalable y caché offline mediante Service Worker.
- Buscador de catálogo, filtros por categoría y ordenación por precio.
- Listas persistentes con cantidades, productos comprados y pendientes.
- Presupuesto y estimación de coste.
- Historial de compras finalizadas.
- Escáner EAN con `BarcodeDetector` cuando el navegador lo soporta; entrada manual alternativa.
- Importación de catálogo JSON y copia de seguridad/restauración de los datos.
- Sin telemetría ni sincronización en la nube.

## Ejecutar

Las PWA y los Service Workers necesitan un contexto seguro: `localhost` o HTTPS. No abras `index.html` directamente con `file://`.

Con Python 3:

```bash
cd mercadona-compra
python3 -m http.server 8080
```

Abre `http://localhost:8080` en el navegador. En móvil, para instalarla desde otro dispositivo, publica la carpeta en un servidor HTTPS de tu propiedad o usa un túnel HTTPS temporal.

## Catálogo completo

El ZIP incluye `catalogo.json` con productos de ejemplo para que la aplicación funcione inmediatamente. No se etiqueta como catálogo completo.

Para descargar un snapshot comunitario:

```bash
python3 tools/sync_catalog.py
```

Opciones:

```bash
python3 tools/sync_catalog.py --out catalogo.json
python3 tools/sync_catalog.py --limit 100 --out catalogo-prueba.json
python3 tools/sync_catalog.py --delay 0.2
```

Después, en la aplicación: **Catálogo → Importar catálogo JSON** y selecciona el `catalogo.json` descargado. Los datos se guardan en IndexedDB y quedan disponibles offline. La descarga puede tardar varios minutos y depende de la disponibilidad del dataset remoto.

### Fuente y limitaciones

El sincronizador usa el dataset comunitario `manurruis/mercadona-catalog` alojado en Hugging Face, que se describe como una exportación semanal de la interfaz/API de la tienda online de Mercadona. No es una API oficial ni un canal respaldado por Mercadona. Puede cambiar, estar incompleto o dejar de estar disponible. Los productos, formatos, imágenes y precios online pueden variar por zona y no garantizan disponibilidad ni precio en una tienda física concreta.

Repositorio/documentación de referencia:
- https://huggingface.co/datasets/manurruis/mercadona-catalog
- https://github.com/datania/mercadona-catalog
- https://github.com/datania/mercadona-catalog/blob/main/api.md

Respeta las condiciones de uso y límites de las fuentes. El sincronizador usa una pausa entre descargas y no intenta eludir restricciones.

## Escaneo de códigos de barras

El lector utiliza la API `BarcodeDetector` nativa del navegador. La compatibilidad depende del navegador y del dispositivo; normalmente requiere HTTPS o localhost y permiso de cámara. En navegadores sin soporte se puede introducir el EAN manualmente. El código solo encontrará coincidencia si el catálogo importado contiene ese EAN.

## Privacidad y almacenamiento

Todos los datos de uso se guardan localmente en IndexedDB. No hay cuentas ni servidor de aplicación. Borrar los datos del sitio/navegador elimina la lista y el historial; usa **Ajustes y datos → Exportar copia de seguridad** para conservarlos.

## Estructura

```text
mercadona-compra/
├── index.html
├── styles.css
├── app.js
├── sw.js
├── manifest.webmanifest
├── catalogo.json
├── assets/icon.svg
└── tools/sync_catalog.py
```

## Notas técnicas

- La aplicación está escrita en JavaScript nativo, sin dependencias de terceros.
- El icono SVG permite instalación PWA en navegadores compatibles. Para máxima compatibilidad iOS se recomienda generar iconos PNG 192×192 y 512×512 y añadirlos al manifest.
- La primera visita necesita conexión para descargar los recursos de la app; el Service Worker cachea el núcleo para siguientes aperturas.
- El modo offline no puede descargar catálogo nuevo ni cargar imágenes externas no cacheadas.
