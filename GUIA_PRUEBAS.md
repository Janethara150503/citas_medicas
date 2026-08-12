# Guía de pruebas — Sistema de Citas Médicas

Sigue este orden porque hay dependencias entre tablas (no puedes crear un médico sin
especialidad, ni una cita sin paciente y médico). Antes de empezar, asegúrate de tener
la app corriendo (`python app.py`) y la base de datos creada con `schema.sql`.

---

## 0. Verificar que arranca

1. Corre `python app.py` en la terminal.
2. Abre `http://localhost:8000`.
3. **Esperado:** ves el dashboard "🏥 Citas Médicas" con 4 tarjetas en cero (Citas hoy,
   Pendientes, Pacientes, Médicos) y "No hay citas próximas."
4. Si sale un error de conexión a la base de datos → revisa tu `DATABASE_URL` en `.env`.

---

## 1. Especialidades

1. Ve al menú **Especialidades**.
2. **Esperado:** ya deberías ver 4 precargadas (Medicina General, Pediatría, Cardiología,
   Dermatología) — vienen del `INSERT` al final de `schema.sql`.
3. Agrega una nueva, ej. `Traumatología` / `Lesiones óseas y musculares` → clic **Agregar**.
4. **Esperado:** aparece en la tabla sin recargar errores, la página regresa a `/especialidades/`.
5. Prueba eliminar una que acabas de crear (botón **Eliminar**, confirma el diálogo).
6. **Esperado:** desaparece de la lista.

---

## 2. Médicos

1. Ve al menú **Médicos**.
2. Llena el formulario: nombre, apellido, cédula (opcional), elige una **especialidad**
   del dropdown, teléfono y email → **Registrar**.
3. **Esperado:** el médico aparece en la tabla con el nombre de la especialidad correcto
   (confirma que el `JOIN` con `especialidades` funciona).
4. Registra un **segundo médico** con otra especialidad — lo usarás más adelante para
   probar el reporte "citas por médico".
5. Prueba eliminar uno de prueba y verifica que desaparece.

**Caso borde a probar:** si no hay ninguna especialidad, el formulario debe mostrar el
aviso "Primero registra al menos una especialidad" en vez de un dropdown vacío roto.

---

## 3. Pacientes

1. Ve al menú **Pacientes**.
2. Registra 2–3 pacientes con nombre, apellido, fecha de nacimiento, teléfono, email,
   dirección.
3. **Esperado:** aparecen en la tabla ordenados por apellido.
4. Prueba el buscador: escribe parte de un nombre o email en el campo de búsqueda →
   **Buscar**.
5. **Esperado:** la tabla se filtra solo a los que coinciden (nombre, apellido o email).
6. Clic en **Limpiar** → regresa la lista completa.
7. Clic en **Historial** de un paciente sin citas aún.
8. **Esperado:** página de historial vacía con el mensaje "aún no tiene consultas
   registradas" (no debe dar error 500).

---

## 4. Horarios

1. Ve al menú **Horarios**.
2. Elige un médico, un día de la semana, hora de inicio y hora de fin → **Agregar**.
3. **Esperado:** aparece en la tabla con el nombre completo del médico.
4. Agrega un segundo horario para el mismo médico en otro día.
5. Elimina uno y confirma que desaparece.

*(Nota: este módulo registra la disponibilidad declarada, pero el sistema no bloquea
agendar citas fuera de esos horarios — es una posible extensión si tu profesor lo pide).*

---

## 5. Citas — el módulo central

### 5.1 Agendar
1. Ve al menú **Citas**.
2. Elige paciente, médico, fecha (puede ser hoy o futura), hora, y escribe un motivo →
   **Agendar**.
3. **Esperado:** aparece en la tabla con estado `pendiente` (badge amarillo).
4. Ve al **Inicio** (dashboard) y verifica que el contador "Pendientes" subió y que la
   cita aparece en "Próximas citas" si la fecha es hoy o futura.

### 5.2 Probar el choque de horario (validación importante)
1. Agenda **otra** cita con el **mismo médico**, **misma fecha** y **misma hora** que la
   anterior (puedes usar otro paciente).
2. **Esperado:** el sistema NO la crea — muestra el mensaje de error
   "Ese médico ya tiene una cita agendada en esa fecha y hora."
3. Cambia solo la hora un poco y reintenta → ahora sí debe crearse.

### 5.3 Confirmar
1. En una cita `pendiente`, clic **Confirmar**.
2. **Esperado:** el badge cambia a `confirmada` (azul).

### 5.4 Filtrar por estado
1. Usa el dropdown de estado arriba de la tabla (Pendiente / Confirmada / Cancelada / Completada).
2. **Esperado:** la tabla se filtra correctamente según el estado elegido.

### 5.5 Cancelar
1. En una cita `pendiente` o `confirmada`, clic **Cancelar**.
2. Te va a pedir un motivo (prompt del navegador) → escribe algo, ej. "Paciente reagendó".
3. Confirma el diálogo.
4. **Esperado:** el estado cambia a `cancelada` (badge rojo).
5. Ve a **Notificaciones** → debe haber una nueva entrada tipo `cancelada` con tu motivo
   en el mensaje.

### 5.6 Atender / completar (historial de consulta)
1. En una cita `pendiente` o `confirmada`, clic **Atender**.
2. Llena diagnóstico, tratamiento y notas → **Guardar consulta**.
3. **Esperado:** regresa a la lista de citas y esa cita ahora tiene estado `completada`
   (badge verde).
4. Entra de nuevo a esa cita (botón **Ver**) → debe mostrar el registro guardado en la
   tabla de "Historial de esta cita".
5. Ve a **Pacientes** → **Historial** de ese paciente → debe aparecer la consulta con
   médico, fecha, diagnóstico y tratamiento.

---

## 6. Notificaciones

1. Ve al menú **Notificaciones**.
2. **Esperado:** ves al menos 2 entradas (una `agendada` de cuando creaste la cita en
   5.1, y una `cancelada` de 5.5) con el nombre del paciente correcto y el mensaje.
3. Clic **Marcar leída** en una que esté en negritas (no leída).
4. **Esperado:** deja de estar en negritas y el botón cambia a "Leída".

---

## 7. Reportes

1. Ve al menú **Reportes**.
2. **Esperado:** las tarjetas de arriba (Citas totales, Completadas, Canceladas,
   Pacientes, Médicos) reflejan los números reales de lo que ya probaste.
3. Revisa "Citas por especialidad" y "Citas por médico": las barras deben ser
   proporcionales — el médico/especialidad con más citas tiene la barra más larga (100%).
4. Revisa "Citas por estado": debe sumar el total de citas que has creado en total
   (pendientes + confirmadas + canceladas + completadas).

---

## 8. Prueba de extremo a extremo (checklist rápido)

Si quieres una sola corrida que toque todo, sigue este flujo en orden y verifica cada ✅:

1. ✅ Crear especialidad → aparece en Especialidades y en el dropdown de Médicos.
2. ✅ Crear médico con esa especialidad → aparece en Médicos con el nombre de especialidad correcto.
3. ✅ Crear horario para ese médico → aparece en Horarios.
4. ✅ Crear paciente → aparece en Pacientes, buscador lo encuentra.
5. ✅ Agendar cita paciente+médico → aparece `pendiente`, notificación `agendada` creada.
6. ✅ Repetir mismo médico/fecha/hora → sistema rechaza (mensaje de error).
7. ✅ Confirmar cita → badge cambia a `confirmada`.
8. ✅ Atender cita (diagnóstico) → badge cambia a `completada`, aparece en historial del paciente.
9. ✅ Agendar y cancelar una segunda cita → badge `cancelada`, notificación `cancelada` creada, aparece en `cancelaciones` (puedes verificarlo directo en la BD con `SELECT * FROM cancelaciones;`).
10. ✅ Reportes refleja: 1 completada, 1 cancelada, conteo por especialidad y médico correcto.

Si los 10 puntos pasan, los 9 apartados que pediste (pacientes, médicos, especialidades,
horarios, citas, cancelaciones, historial, notificaciones, reportes) están funcionando
de punta a punta.
