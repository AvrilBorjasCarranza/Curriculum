# Guía: conectar Instagram a la skill (API oficial, gratis)

Se hace una vez y dura unos 20 minutos. El token se renueva cada 60 días.
Los nombres de los botones pueden aparecer en francés o en español según tu idioma; pongo los dos.

## Paso A · Cuenta profesional
App de Instagram → tu perfil → ☰ → «Type de compte et outils / Tipo de cuenta y herramientas».
Tiene que poner **Créateur** o **Entreprise**. Si pone «Personnel», cámbiala a «compte professionnel» (es gratis).

## Paso B · Cuenta de desarrolladora en Meta
1. Abre **developers.facebook.com** en el ordenador y pulsa «Commencer / Empezar».
2. Inicia sesión con Facebook y verifica el teléfono o el correo si te lo pide.
3. Cuando pregunte tu rol, elige «Développeur / Desarrollador». No pide tarjeta ni pago. **Si en algún momento te pide pagar, para y avísame.**

## Paso C · Crear la app
1. «Mes apps / Mis apps» → «Créer une app / Crear app».
2. Nombre: `OctoMood Publisher`.
3. Caso de uso: **«Gérer les messages et le contenu sur Instagram / Administrar mensajes y contenido en Instagram»**.
4. Portfolio business: «Je ne veux pas associer de portefeuille pour l'instant / No quiero vincular un portfolio ahora».
5. «Créer l'app / Crear app». Te puede pedir la contraseña de Facebook.

## Paso D · Hacerte «testeuse» de tu propia app
1. En la app: menú de la izquierda → «Rôles de l'app / Roles de la app» → «Rôles» → «Ajouter des personnes / Agregar personas» → **«Testeur Instagram / Tester de Instagram»** → escribe tu @ de Instagram.
2. Acepta la invitación en **instagram.com** (en el ordenador): Paramètres → «Apps et sites web / Apps y sitios web» → «Invitations de testeur / Invitaciones de tester» → «Accepter».

## Paso E · Permisos y token
1. En la app: «Cas d'utilisation / Casos de uso» → «Personnaliser / Personalizar» en el de Instagram.
2. Comprueba que estos tres permisos están añadidos: `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_insights`.
3. Abre «Configuration de l'API avec la connexion Instagram / Configuración de la API con inicio de sesión de Instagram».
4. En «Générer des tokens d'accès / Generar tokens de acceso» → «Ajouter un compte / Agregar cuenta» → inicia sesión en Instagram → «Autoriser».
5. Pulsa «Générer le token / Generar token» y cópialo. Es un texto largo que empieza por `IG…`.

## Paso F · Dármelo de forma segura
**No lo pegues en el chat.** Dime «ya tengo el token» y te aparecerá un **formulario seguro**. Pégalo ahí.
Yo no llego a ver el token: el entorno de la nube lo guarda y lo añade solo a las peticiones a Instagram.

## Renovar el token (cada ~60 días)
Te enviaré un recordatorio. Repite el Paso E.4–E.5 y pégalo en el mismo formulario seguro (o en la configuración del entorno, «network secrets»).

## Qué puede hacer la app y qué no
- Sí: ver tu cuenta, leer las estadísticas y publicar reels **solo después de que tú respondas «oui»**.
- No: leer mensajes privados, seguir cuentas, dar «me gusta» ni gastar dinero.
- Para revocarla: instagram.com → Paramètres → «Apps et sites web» → quitar «OctoMood Publisher».
