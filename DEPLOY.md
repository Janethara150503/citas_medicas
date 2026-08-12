# Despliegue: GitHub + Supabase + Render

Este proyecto sigue el mismo flujo que usaste en `gestor_gastos`. Aquí están los pasos
exactos, y al final una checklist de pruebas para verificar que quedó bien en producción.

---

## 1. Supabase (base de datos)

1. Entra a [supabase.com](https://supabase.com) → **New project**.
2. Ponle nombre (ej. `citas-medicas`), elige una contraseña para la base de datos
   (guárdala, la necesitas para la cadena de conexión) y la región más cercana.
3. Espera a que termine de aprovisionar (1-2 min).
4. Ve a **Project Settings → Database → Connection string** y copia la que dice
   **URI** (modo *Session pooler* o *Direct connection*, cualquiera funciona para este
   proyecto). Se ve así:
   ```
   postgresql://postgres:[TU-PASSWORD]@db.xxxxxxxx.supabase.co:5432/postgres
   ```
   Reemplaza `[TU-PASSWORD]` por la contraseña que pusiste en el paso 2.
5. Ve a **SQL Editor** (menú lateral) → **New query**.
6. Pega el contenido completo de `schema.sql` (incluido en el proyecto) → **Run**.
7. **Verifica:** ve a **Table Editor** → deberías ver las 8 tablas
   (`especialidades`, `medicos`, `horarios`, `pacientes`, `citas`, `cancelaciones`,
   `historial_consultas`, `notificaciones`) y que `especialidades` ya tiene 4 filas.

---

## 2. GitHub (repositorio)

1. Crea un repo nuevo en GitHub, ej. `citas-medicas` (puede ser privado).
2. En tu máquina, dentro de la carpeta `citas_medicas`:
   ```bash
   git init
   git add .
   git commit -m "Sistema de citas médicas: estructura inicial"
   git branch -M main
   git remote add origin git@github.com:TU-USUARIO/citas-medicas.git
   git push -u origin main
   ```
3. **Importante:** el `.gitignore` ya excluye `.env` y `venv/` — confirma que `git status`
   no te muestre esos archivos antes de hacer commit, para no subir tu contraseña de Supabase.
4. **Verifica:** entra a tu repo en GitHub y confirma que se ven `app.py`, `db.py`,
   `routes/`, `templates/`, `schema.sql`, `requirements.txt`, `Procfile` — y que **no**
   se ve `.env`.

---

## 3. Render (hosting)

1. Entra a [render.com](https://render.com) → **New +** → **Web Service**.
2. Conecta tu cuenta de GitHub y elige el repo `citas-medicas`.
3. Configura:
   - **Name:** `citas-medicas` (o el que quieras — será parte de tu URL pública)
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app` (ya lo dejé también en el `Procfile`, Render
     lo detecta solo, pero puedes ponerlo explícito por si acaso)
4. En la sección **Environment Variables**, agrega:
   - `DATABASE_URL` = la cadena de conexión de Supabase que copiaste en el paso 1.4
5. Clic **Create Web Service**. Render va a instalar dependencias y desplegar
   (tarda 2-5 min la primera vez).
6. **Verifica:** cuando el estado quede en verde ("Live"), abre la URL que te da Render
   (algo como `https://citas-medicas.onrender.com`) — debes ver el dashboard igual que
   en local.

---

## 4. Checklist de pruebas en producción

Repite la versión corta de la guía de pruebas, pero contra la URL de Render en vez de
`localhost:8000`:

1. ✅ Abrir la URL de Render → carga el dashboard sin error 500.
2. ✅ Crear una especialidad → recarga la página → sigue ahí (confirma que sí está
   escribiendo a Supabase y no a una base local).
3. ✅ Crear un médico y un paciente.
4. ✅ Agendar una cita → verifica en Supabase (**Table Editor → citas**) que apareció la fila.
5. ✅ Cancelar esa cita → verifica en Supabase que apareció una fila en **cancelaciones**
   y otra en **notificaciones**.
6. ✅ Revisar **Reportes** en la URL pública → los números deben coincidir con lo que
   ves directamente en las tablas de Supabase.

Si algo falla en producción pero funcionaba en local, lo primero que hay que revisar:

| Síntoma | Causa probable |
|---|---|
| Error 500 al abrir la app | `DATABASE_URL` mal copiada en Render (revisa la contraseña) |
| "relation does not exist" | No corriste `schema.sql` en Supabase, o lo corriste en otra base |
| Cambios de código no se ven | Falta hacer `git push`, o Render sigue en el deploy anterior |
| Build falla en Render | Revisa el log de build — normalmente falta algo en `requirements.txt` |

---

## 5. Flujo de trabajo para siguientes cambios

Igual que en `gestor_gastos` (viste que tenían una rama `feature/filtro-categoria`):

```bash
git checkout -b feature/nombre-de-tu-cambio
# ... haces cambios ...
git add .
git commit -m "Descripción del cambio"
git push -u origin feature/nombre-de-tu-cambio
```

Luego abres un Pull Request en GitHub hacia `main`. Si activaste **Auto-Deploy** en
Render (viene activado por default), cada push a `main` vuelve a desplegar solo.
