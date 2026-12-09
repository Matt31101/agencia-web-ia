---
name: diseno-web
description: Diseñar y revisar pantallas web del proyecto con su estilo, sus estados y accesibilidad.
---

# Diseño web

## Cuándo usarla

Al crear o rediseñar una pantalla, un componente o un estado visual. No aplica
a lógica de negocio ni a la API.

## Antes de diseñar

1. Lee `docs/producto.md` para conocer las reglas del producto.
2. Mira la pantalla actual y `frontend/src/components/`; reutiliza antes de
   crear.
3. Comprueba qué datos reales hay disponibles en `frontend/src/api.js`.

## Estilo del proyecto

- Fondo `bg-slate-950`; tarjetas `bg-slate-900/60` con `border-slate-800`.
- Acento `indigo`; texto principal `text-slate-100`, secundario `text-slate-400`.
- Radios `rounded-lg` y `rounded-2xl`; separación con `space-y-*` y `gap-*`.
- Tipografía del sistema; jerarquía por tamaño y peso, no por color.
- Sin gradientes decorativos, sombras fuertes ni animaciones gratuitas.

## Composición

- Un objetivo principal por pantalla y una acción primaria visible.
- Móvil primero: 360 px, luego 768 px y escritorio.
- Tablas en escritorio → tarjetas en móvil.
- Agrupa datos relacionados; no llenes la pantalla de bordes.

## Estados obligatorios

- **Cargando:** indicador o texto, sin saltos de layout.
- **Vacío:** explica qué hacer a continuación.
- **Error:** qué pasó y cómo resolverlo, en español simple.
- **Resultado:** confirma la acción y muestra el dato clave.

## Formularios

- `label` visible en cada campo; `placeholder` solo como ejemplo.
- Errores junto al campo, no en un aviso lejano.
- Botón deshabilitado mientras se envía.
- No se pierde lo escrito si falla el envío.

## Accesibilidad

- Foco visible en todo elemento interactivo.
- Contraste AA (4.5:1 en texto normal).
- `button` para acciones y `a` para navegar.
- Texto alternativo en imágenes con significado.
- No usar solo el color para indicar estado.

## Verificación

- Abrir en 360 px, 768 px y escritorio.
- Probar los cuatro estados.
- Navegar con Tab y comprobar el foco.
