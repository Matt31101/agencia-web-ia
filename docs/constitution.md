# Constitución

Principios permanentes del proyecto. Cada uno debe poder comprobarse mirando el
trabajo terminado. Solo se modifica con aprobación explícita del usuario.

## 1. La spec manda

Ningún cambio de comportamiento sin una spec o una instrucción explícita del
usuario. Si el código no coincide con la spec, se corrige el código; no se
reescribe la spec para justificarlo.

## 2. Simplicidad primero

Se elige la solución más simple que funcione. No se añade una capa,
abstracción o dependencia sin una necesidad demostrada y aprobación previa.

## 3. Lógica separada de la interfaz

Las reglas de negocio viven en `backend/app/services/`. Los routers exponen y
los componentes muestran; ninguno decide reglas por su cuenta.

## 4. Verificación real

Nada se da por terminado sin haberlo ejecutado. Cada afirmación de "funciona"
va acompañada de la evidencia: comando, resultado o captura.

## 5. Datos del usuario a salvo

Prohibido borrar o recrear datos para resolver un problema. Los cambios de
esquema son aditivos y pasan por una migración que conserva lo existente.

## 6. Memoria entre sesiones

Al terminar una tarea, `MEMORY.md` describe el estado real: lo hecho, lo que
queda, las decisiones y los errores a evitar. Lo obsoleto se reemplaza.

## 7. Seguridad y consentimiento

Los secretos viven en `backend/.env`, fuera del repositorio. Nada se publica ni
se envía a terceros sin autorización humana explícita.

## 8. El usuario es principiante

Las explicaciones son en español simple, con pasos comprobables y sin jerga
innecesaria. Si una decisión técnica es inevitable, se explica el porqué en una
frase.
