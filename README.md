# Compra PWA 2.0
Aplicación local-first multisupermercado. Fuente: [OpenCesta](https://github.com/ruvelro/opencesta), dataset ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/). Los datos derivados mantienen esa licencia y atribución. No es una aplicación oficial de los supermercados.

## GitHub Pages
1. Exporta una copia de seguridad desde la versión anterior.
2. Sube el contenido de esta carpeta a la raíz del mismo repositorio, incluyendo `.github/workflows/pages.yml`.
3. Settings > Pages > Source: **GitHub Actions**.
4. Actions > Compra PWA - OpenCesta > Run workflow > main.
5. Comprueba que termina correctamente. Abre tu URL habitual en Safari.
6. La actualización diaria está programada a las 15:30 UTC. También puedes ejecutarla manualmente.
Si falla el importador, el despliegue no reemplaza la versión publicada. Revisa los logs.

## Uso local en Linux
python3 -m venv .venv
source .venv/bin/activate
pip install pyarrow
python tools/sync_catalog.py
python -m http.server 8000
Abre http://localhost:8000.

## Datos y limitaciones
Mercadona se filtra a vlc1 como aproximación al CP 46025; no se ha verificado su correspondencia exacta. Dia y Ahorramás utilizan las zonas publicadas por OpenCesta; no se garantiza disponibilidad local (Ahorramás Madrid). Solo aparecen cadenas con datos. El catálogo de muestra se conserva para el arranque sin datos reales. El botón Actualizar descarga el último JSON publicado por tu Pages. Los datos se guardan en la base IndexedDB existente, sin borrar listas, ajustes ni historial. Las listas antiguas conservan los precios guardados, pero pueden requerir volver a seleccionar productos para compararlos debido a los nuevos identificadores. Los EAN dependen de la fuente. Las similitudes son aproximaciones léxicas, no equivalencias verificadas por OpenCesta; no se usan para sumar cestas automáticamente. Las cestas parciales se identifican y excluyen envío. El escáner de cámara depende de BarcodeDetector; introduce el EAN manualmente si no está disponible. Sincronizador no probado contra releases en vivo en este entorno.
