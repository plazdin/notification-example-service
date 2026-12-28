import html


def reschedule_appointment_html(payload: dict) -> str:
    body = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
        <meta charset="UTF-8">
        <title>Aviso de Reprogramación - ExampleApp</title>
        </head>
        <body style="margin:0; padding:0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
        <table width="100%" cellpadding="0" cellspacing="0">
            <tr>
            <td align="center" style="padding: 20px 0;">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
                <tr style="background-color: #d9534f;">
                    <td style="padding: 20px; color: #ffffff; text-align: center;">
                    <h1 style="margin: 0; font-size: 24px;">Atención: Cambio Operativo</h1>
                    <p style="margin: 5px 0 0; font-size: 16px;">Acción requerida sobre turno agendado</p>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 30px;">
        <p style="font-size: 16px; color: #333333; margin: 0;">
        Estimado/a <strong>{html.escape(str(payload.get("user_name", "Usuario")))}</strong>,
        </p>
        <p style="font-size: 16px; color: #333333; margin: 15px 0 20px;">
        Debido a cambios en la configuración de los slots de la sucursal <strong>{html.escape(str(payload.get("subsidiary_name")))}</strong>,
        el siguiente turno ha sido afectado y debe ser <strong>RE-AGENDADO</strong>.
        </p>

        <table width="100%" cellpadding="10" cellspacing="0" style="border-collapse: collapse; background-color: #f9f9f9; border: 1px solid #dddddd;">
        <tr>
        <td style="font-weight: bold; color: #d9534f; width: 30%;">Caso comercial:</td>
        <td>{html.escape(str(payload.get("comercial_case")))}</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: #d9534f;">Horario Original:</td>
        <td>{payload.get("original_date")}</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: #d9534f;">Motivo:</td>
        <td>Modificación operativa de la sucursal (Capacidad u Horarios).</td>
        </tr>
        </table>

        <p style="font-size: 16px; color: #333333; margin: 20px 0 0;">
        Por favor, póngase en contacto con el cliente y seleccione un nuevo horario disponible.
        </p>
                    </td>
                </tr>
                <tr style="background-color: #eeeeee;">
                    <td style="padding: 20px; text-align: center; font-size: 12px; color: #777777;">
                    © 2025 ExampleApp | Notificación automática de sistema.
                    </td>
                </tr>
                </table>
            </td>
            </tr>
        </table>
        </body>
        </html>
    """
    return body
