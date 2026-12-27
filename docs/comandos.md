# Comandos del proyecto

## Empezar a trabajar (cada vez)
1. Abrir Docker Desktop y esperar "Engine running"
2. `docker compose up -d`
3. `.venv\Scripts\Activate.ps1`   (el prompt debe decir `(.venv)`)
4. `uvicorn app.main:app --reload`
5. Abrir http://localhost:8000/docs

## Terminar
- `Ctrl+C` en la terminal de uvicorn
- (Docker puede quedarse prendido)

## Git (el ciclo diario)
```
git status
git add .
git commit -m "feat: lo que hice"
git push
```
Prefijos: feat (nuevo), fix (arreglo), refactor (ordenar), test, docs, chore

## PostgreSQL
Entrar: `docker compose exec postgres psql -U marketplace -d marketplace`
Dentro (prompt `marketplace=#`):
- `\pset pager off`  quita el paginador
- `\dt`  lista tablas
- `\d tabla`  estructura de una tabla
- `\q`  salir
- Las consultas SQL terminan en `;`

Cargar el esquema:
`Get-Content db/schema.sql | docker compose exec -T postgres psql -U marketplace -d marketplace`

Reiniciar la base desde cero (BORRA TODO):
```
docker compose down -v
docker compose up -d
Start-Sleep -Seconds 10
```
y volver a cargar el esquema.

## Si algo falla
- "uvicorn no se reconoce" -> falta activar el .venv
- "No module named ..." -> falta activar el .venv
- Error de conexión a la base -> Docker Desktop apagado o `docker compose up -d`
- No aparece lo nuevo en /docs -> Ctrl+C y arrancar uvicorn de nuevo
- Puerto 8000 ocupado -> `Get-NetTCPConnection -LocalPort 8000`
- SQL pegado en PowerShell da error -> primero entrar a psql