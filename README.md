# Agencia Web IA

Plataforma local que encuentra negocios, analiza su presencia digital con IA,
genera webs personalizadas y prepara propuestas comerciales.

## Requisitos ya instalados

- Python 3.13 (entorno aislado en `.venv`)
- Node.js 24
- Git
- VS Code

Comprobar en cualquier momento:

```powershell
.\verificar-entorno.ps1
```

## Estructura

```
agencia-web/
├── backend/          API con Python + FastAPI
│   ├── app/
│   │   ├── main.py       arranque del servidor
│   │   ├── config.py     configuración y rutas
│   │   ├── database.py   conexión SQLite
│   │   ├── models/       tablas
│   │   ├── schemas/      validación
│   │   ├── routers/      endpoints
│   │   └── services/     IA, buscador, generadores
│   ├── requirements.txt
│   └── .env.example
├── frontend/         React + Vite + Tailwind
├── datos/            base de datos SQLite
└── verificar-entorno.ps1
```

## Arrancar el proyecto (2 terminales)

### Terminal 1 — backend

```powershell
cd C:\Users\Usuario\agencia-web
.\.venv\Scripts\Activate.ps1
cd backend
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Documentación interactiva: http://127.0.0.1:8000/docs

### Terminal 2 — frontend

```powershell
cd C:\Users\Usuario\agencia-web\frontend
npm run dev
```

- Web: http://localhost:5173

Debes ver **"Backend conectado"** en verde.

## Configuración y secretos

Copia `backend\.env.example` a `backend\.env` y rellena las claves cuando lleguen
las etapas de IA y buscador. El archivo `.env` nunca se sube a Git.

## Etapas

- [x] 1. Entorno instalado y verificado
- [x] 2. Estructura del proyecto y conexión frontend ↔ backend
- [ ] 3. Backend y base de datos (tablas)
- [ ] 4. Buscador de negocios
- [ ] 5. Inteligencia artificial
- [ ] 6. Generador de páginas web
- [ ] 7. Generador de propuestas
- [ ] 8. Dashboard
- [ ] 9. Automatización
- [ ] 10. Pruebas con negocios reales
- [ ] 11. Preparación comercial
