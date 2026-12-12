PAGINA WEB - GRUPO 1

Instalacion en macOS:
1. Abre Terminal dentro de esta carpeta.
2. python3 -m venv venv
3. source venv/bin/activate
4. pip install -r requirements.txt
5. python app.py
6. Abre http://127.0.0.1:5002

Los archivos se guardan en static/uploads y los registros en resources.db.
Formatos: PDF, PNG, JPG, JPEG, WEBP y TEX. Limite: 20 MB.

IMPORTANTE: esta version no tiene inicio de sesion ni permisos. Cualquier
visitante puede publicar y eliminar recursos. Antes de publicarla en internet,
protege esas acciones con autenticacion, CSRF y una clave secreta segura.
