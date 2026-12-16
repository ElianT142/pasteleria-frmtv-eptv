#!/bin/sh
# Arranque para Railway. Si hay un volumen, la base y las fotos viven ahí y sobreviven a cada despliegue.
DATOS="${RAILWAY_VOLUME_MOUNT_PATH:-}"

if [ -n "$DATOS" ]; then
  # Primera vez, o si RESETEAR_DATOS=1: copia la base y las fotos del repositorio al volumen.
  if [ ! -f "$DATOS/db.sqlite3" ] || [ "$RESETEAR_DATOS" = "1" ]; then
    cp -f db.sqlite3 "$DATOS/db.sqlite3"
    rm -rf "$DATOS/media"
    cp -r media "$DATOS/media"
  fi
fi

python manage.py collectstatic --noinput
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}"