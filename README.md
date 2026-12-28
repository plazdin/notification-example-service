# WebSocket Notification Service

Especificación técnica para la integración del servicio de notificaciones en tiempo real.

---

## 1. Endpoint

```
ws/path/to/notification/ws
```

---

## 2. Instrucciones de Uso y Autenticación

### Paso 1: Handshake

Realizar la conexión inicial al endpoint indicado arriba.

### Paso 2: Autorización

Dentro de los primeros **5 segundos** posteriores a la conexión, el cliente **debe** enviar un mensaje de texto con el token de acceso. De lo contrario, el servidor cerrará la conexión.

**Ejemplo de mensaje de autenticación:**

```json
{
    "Authentication": "Bearer your_access_token_here",
    "system_name": "NEXUS"
}
```

> ⚠️ Si el mensaje de autorización no se envía dentro del plazo o tiene un formato incorrecto, el servidor responderá con un `ErrorResponse` y cerrará la conexión con código `1008`.

---

## 3. Payload de Notificaciones

Una vez autenticado, el servidor enviará periódicamente un array de objetos en formato `camelCase`.

**Estructura de cada objeto:**

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | `int` | Identificador único de la notificación. |
| `message` | `str` | Cuerpo del mensaje. |
| `title` | `str` | Asunto de la notificación. |
| `topic` | `str` | Contexto principal al que pertenece. |
| `objectId` | `str \| int \| null` | ID del objeto de contexto asociado. |
| `readAt` | `datetime \| null` | Fecha y hora en que fue leída. `null` si no fue leída. |
| `attachments` | `list[str]` | Lista de UUIDs de archivos adjuntos al mensaje. |
| `wasRead` | `bool` | Indica si la notificación ya fue leída. |

**Ejemplo de respuesta:**

```json
[
  {
    "id": 1,
    "message": "Peritaje mecánico para cliente Juan Pérez finalizado exitosamente!",
    "title": "MECHANICAL REVISION",
    "topic": "Main context of the notification",
    "objectId": "998877",
    "readAt": null,
    "attachments": [
      "557cf6e9-f8e5-4b45-b806-0cd3e1b8bd81",
      "c79665ae-f80f-45f2-acab-a36d57895516"
    ],
    "wasRead": false
  }
]
```

---

## 4. Manejo de Errores

Si ocurre un error durante la conexión o la autenticación, el servidor enviará un objeto `ErrorResponse` **antes de cerrar la conexión**.

**Esquema del error:**

```json
{
    "errorCode": "string",
    "msg": "string",
    "data": "any",
    "exc": "string | null" # solo presente en dev / local
}
```

> El campo `exc` solo estará presente si el servidor tiene habilitada la exposición de excepciones.

**Excepciones posibles:**

| `errorCode` | Causa | Mensaje | Close Code |
|---|---|---|---|
| `Auth_Timeout` | El cliente no envió el payload de autenticación dentro de los primeros 5 segundos. | `User should send "auth" param within 5 seconds after first connection to persist the websocket.` | `1008` |
| `Token_Not_Provided` | El campo `Authentication` no está presente en el JSON enviado. | `Token was not provided on auth payload.` | `1008` |
| `System_Name_Not_Provided` | El campo `system_name` no está presente en el JSON enviado. | `system_name was not provided on auth payload.` | `1008` |
| `Invalid_System_Name` | El valor de `system_name` no es NEXUS ni EXAMPLE. | `system_name must be one of: NEXUS, EXAMPLE.` | `1008` |
| `User_Not_Enabled` | El usuario existe en el sistema pero no está habilitado. | `User exists but is not enabled.` | `1008` |

**Ejemplo de respuesta de error:**

```json
{
    "errorCode": "Auth_Timeout",
    "msg": "User should send \"auth\" param within 5 seconds after first connection to persist the websocket.",
    "data": null,
    "exc": null
}
```

---

## 5. Flujo Completo

```
Cliente                                 Servidor
  |                                         |
  |──── WS Connect ────────────────────────>|
  |                                         |  (espera hasta 5 seg)
  |──── {"Authentication": "Bearer ...", "system_name": "NEXUS"} ───>|
  |                                         |  (valida token)
  |<──── [{ ...notificación }, ...] ────────|
  |<──── [{ ...notificación }, ...] ────────|
  |                          ...            |
  |                                         |
  |        (si falla la auth)               |
  |<──── { "errorCode": "...", ... } ───────|
  |<──── CLOSE 1008 ────────────────────────|
```
